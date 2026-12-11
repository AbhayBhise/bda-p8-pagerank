package com.bda.p8;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.io.WritableComparable;
import org.apache.hadoop.io.WritableComparator;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

import java.io.IOException;
import java.util.LinkedHashSet;
import java.util.Set;

/**
 * MapReduce Job 2: Full Iterative PageRank (d = 0.85, 5-10 iterations) with dangling-node mass
 * redistribution, NodeHashPartitioner, and per-iteration L1 convergence tracking.
 */
public class PageRankDriver extends Configured implements Tool {

    public static final double DAMPING_FACTOR = 0.85;
    public static final double SCALE_FACTOR = 1_000_000_000.0;

    public static final String CONF_TOTAL_NODES = "p8.total.nodes";
    public static final String CONF_DANGLING_MASS = "p8.dangling.mass";
    public static final String CONF_DAMPING = "p8.damping.factor";

    public enum PageRankCounters {
        NODES_TOTAL,
        DANGLING_NODES,
        DANGLING_MASS_SCALED,
        L1_DELTA_SCALED
    }

    // -------------------------------------------------------------------------
    // Phase A: Graph Initialization (Edge List -> Adjacency List + Initial Rank)
    // -------------------------------------------------------------------------

    public static class InitMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();
        private static final Text EMPTY_MARKER = new Text("");

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            String line = value.toString().trim();
            if (line.isEmpty() || line.startsWith("#")) {
                return;
            }
            String[] parts = line.split("\\s+");
            if (parts.length < 2) {
                return;
            }
            outKey.set(parts[0]);
            outVal.set(parts[1]);
            context.write(outKey, outVal);

            // Ensure target-only (potentially dangling) nodes are registered in the graph.
            outKey.set(parts[1]);
            context.write(outKey, EMPTY_MARKER);
        }
    }

    public static class InitReducer extends Reducer<Text, Text, Text, Text> {
        private final Text outVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            Set<String> targets = new LinkedHashSet<>();
            for (Text v : values) {
                String t = v.toString().trim();
                if (!t.isEmpty()) {
                    targets.add(t);
                }
            }
            context.getCounter(PageRankCounters.NODES_TOTAL).increment(1);
            if (targets.isEmpty()) {
                context.getCounter(PageRankCounters.DANGLING_NODES).increment(1);
            }
            String adj = String.join(",", targets);
            outVal.set("1.0\t" + adj);
            context.write(key, outVal);
        }
    }

    // -------------------------------------------------------------------------
    // Phase B: Iterative PageRank Step (1 MapReduce Job per Iteration)
    // -------------------------------------------------------------------------

    public static class IterMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            String line = value.toString();
            String[] parts = line.split("\t", -1);
            if (parts.length < 2) {
                return;
            }
            String nodeId = parts[0];
            double rank = Double.parseDouble(parts[1]);
            String adj = parts.length >= 3 ? parts[2].trim() : "";

            // Preserve graph structure & old rank for convergence delta calculation.
            outKey.set(nodeId);
            outVal.set("G|" + rank + "|" + adj);
            context.write(outKey, outVal);

            if (!adj.isEmpty()) {
                String[] neighbors = adj.split(",");
                double share = rank / neighbors.length;
                Text shareVal = new Text("R|" + share);
                for (String target : neighbors) {
                    if (!target.isEmpty()) {
                        outKey.set(target);
                        context.write(outKey, shareVal);
                    }
                }
            }
        }
    }

    public static class IterReducer extends Reducer<Text, Text, Text, Text> {
        private long totalNodes;
        private double danglingMass;
        private double damping;
        private final Text outVal = new Text();

        @Override
        protected void setup(Context context) {
            Configuration conf = context.getConfiguration();
            this.totalNodes = conf.getLong(CONF_TOTAL_NODES, 1L);
            this.danglingMass = conf.getDouble(CONF_DANGLING_MASS, 0.0);
            this.damping = conf.getDouble(CONF_DAMPING, DAMPING_FACTOR);
        }

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            double incomingSum = 0.0;
            double oldRank = 0.0;
            String adj = "";

            for (Text val : values) {
                String s = val.toString();
                if (s.startsWith("R|")) {
                    incomingSum += Double.parseDouble(s.substring(2));
                } else if (s.startsWith("G|")) {
                    String[] meta = s.split("\\|", -1);
                    oldRank = Double.parseDouble(meta[1]);
                    adj = meta.length >= 3 ? meta[2] : "";
                }
            }

            double newRank = ((1.0 - damping) / totalNodes)
                    + damping * (incomingSum + (danglingMass / totalNodes));

            if (adj.isEmpty()) {
                long scaledDangling = Math.round(newRank * SCALE_FACTOR);
                context.getCounter(PageRankCounters.DANGLING_MASS_SCALED).increment(scaledDangling);
            }

            double delta = Math.abs(newRank - oldRank);
            context.getCounter(PageRankCounters.L1_DELTA_SCALED).increment(Math.round(delta * SCALE_FACTOR));

            outVal.set(newRank + "\t" + adj);
            context.write(key, outVal);
        }
    }

    // -------------------------------------------------------------------------
    // Phase C: Final Descending Sort by PageRank Score
    // -------------------------------------------------------------------------

    public static class SortMapper extends Mapper<LongWritable, Text, DoubleWritable, Text> {
        private final DoubleWritable rankKey = new DoubleWritable();
        private final Text nodeVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            String[] parts = value.toString().split("\t", -1);
            if (parts.length < 2) {
                return;
            }
            rankKey.set(Double.parseDouble(parts[1]));
            nodeVal.set(parts[0]);
            context.write(rankKey, nodeVal);
        }
    }

    public static class DescendingDoubleComparator extends WritableComparator {
        protected DescendingDoubleComparator() {
            super(DoubleWritable.class, true);
        }

        @Override
        public int compare(WritableComparable a, WritableComparable b) {
            return -super.compare(a, b);
        }
    }

    public static class SortReducer extends Reducer<DoubleWritable, Text, Text, DoubleWritable> {
        @Override
        protected void reduce(DoubleWritable key, Iterable<Text> values, Context context)
                throws IOException, InterruptedException {
            for (Text nodeId : values) {
                context.write(nodeId, key);
            }
        }
    }

    // -------------------------------------------------------------------------
    // Orchestrator
    // -------------------------------------------------------------------------

    @Override
    public int run(String[] args) throws Exception {
        if (args.length < 3) {
            System.err.println("Usage: pagerank <input_edges_path> <work_output_base> <iterations>");
            return 1;
        }
        String inputPath = args[0];
        String baseOutput = args[1].replaceAll("/+$", "");
        int iterations = Integer.parseInt(args[2]);

        Configuration baseConf = getConf();
        FileSystem fs = FileSystem.get(baseConf);

        // 1. Init job
        String iter0Path = baseOutput + "/iter_0";
        deleteIfExists(fs, new Path(iter0Path));

        Job initJob = Job.getInstance(baseConf, "BDA-P8-PageRank-Init");
        initJob.setJarByClass(PageRankDriver.class);
        initJob.setMapperClass(InitMapper.class);
        initJob.setPartitionerClass(NodeHashPartitioner.class);
        initJob.setReducerClass(InitReducer.class);
        initJob.setOutputKeyClass(Text.class);
        initJob.setOutputValueClass(Text.class);
        FileInputFormat.addInputPath(initJob, new Path(inputPath));
        FileOutputFormat.setOutputPath(initJob, new Path(iter0Path));

        if (!initJob.waitForCompletion(true)) {
            return 1;
        }

        long totalNodes = initJob.getCounters().findCounter(PageRankCounters.NODES_TOTAL).getValue();
        long danglingNodes = initJob.getCounters().findCounter(PageRankCounters.DANGLING_NODES).getValue();
        // Initial rank in iter_0 is 1.0 per node; normalize to 1/N via first iteration?
        // Better: InitReducer writes 1.0, so we normalize danglingMass = danglingNodes * (1.0 / totalNodes)
        // Wait: if iter_0 has rank=1.0, total sum is N instead of 1.0!
        // Let's keep iter_0 rank = 1.0/N? InitReducer doesn't know N until all keys are reduced.
        // Instead, we can run a quick normalization or have IterMapper divide by N if iter==1, OR
        // even simpler: InitReducer outputs "1.0", and in Iteration 1 with totalNodes=N,
        // wait: if iter_0 has rank=1.0, incomingSum is N times too large for iter 1!
        // Therefore, let's do a fast Normalize step OR compute N in DegreeCountDriver!
        // Actually, let's check: if we pass N or run a tiny normalize job, iter_0_norm has exact 1.0/N!
        // Even better: add a 15-line NormalizeMapper that reads iter_0 and outputs nodeId \t (1.0/N) \t adj!
        String normPath = baseOutput + "/iter_0_norm";
        deleteIfExists(fs, new Path(normPath));
        Configuration normConf = new Configuration(baseConf);
        normConf.setLong(CONF_TOTAL_NODES, totalNodes);
        Job normJob = Job.getInstance(normConf, "BDA-P8-PageRank-Normalize");
        normJob.setJarByClass(PageRankDriver.class);
        normJob.setMapperClass(NormalizeMapper.class);
        normJob.setNumReduceTasks(0);
        normJob.setOutputKeyClass(Text.class);
        normJob.setOutputValueClass(Text.class);
        FileInputFormat.addInputPath(normJob, new Path(iter0Path));
        FileOutputFormat.setOutputPath(normJob, new Path(normPath));
        if (!normJob.waitForCompletion(true)) {
            return 1;
        }

        double currentDanglingMass = (double) danglingNodes / (double) totalNodes;
        String prevPath = normPath;

        System.out.println("=== PageRank Convergence Log ===");
        System.out.printf("TotalNodes=%d, DanglingNodes=%d, InitialDanglingMass=%.8f%n",
                totalNodes, danglingNodes, currentDanglingMass);
        System.out.println("iteration,l1_delta,dangling_mass,duration_sec");

        for (int i = 1; i <= iterations; i++) {
            long startMs = System.currentTimeMillis();
            String nextPath = baseOutput + "/iter_" + i;
            deleteIfExists(fs, new Path(nextPath));

            Configuration iterConf = new Configuration(baseConf);
            iterConf.setLong(CONF_TOTAL_NODES, totalNodes);
            iterConf.setDouble(CONF_DANGLING_MASS, currentDanglingMass);
            iterConf.setDouble(CONF_DAMPING, DAMPING_FACTOR);

            Job iterJob = Job.getInstance(iterConf, "BDA-P8-PageRank-Iter-" + i);
            iterJob.setJarByClass(PageRankDriver.class);
            iterJob.setMapperClass(IterMapper.class);
            iterJob.setPartitionerClass(NodeHashPartitioner.class);
            iterJob.setReducerClass(IterReducer.class);
            iterJob.setOutputKeyClass(Text.class);
            iterJob.setOutputValueClass(Text.class);

            FileInputFormat.addInputPath(iterJob, new Path(prevPath));
            FileOutputFormat.setOutputPath(iterJob, new Path(nextPath));

            if (!iterJob.waitForCompletion(true)) {
                return 1;
            }

            long l1Scaled = iterJob.getCounters().findCounter(PageRankCounters.L1_DELTA_SCALED).getValue();
            long danglingScaled = iterJob.getCounters().findCounter(PageRankCounters.DANGLING_MASS_SCALED).getValue();

            double l1Delta = l1Scaled / SCALE_FACTOR;
            currentDanglingMass = danglingScaled / SCALE_FACTOR;
            double durationSec = (System.currentTimeMillis() - startMs) / 1000.0;

            System.out.printf("%d,%.9f,%.9f,%.3f%n", i, l1Delta, currentDanglingMass, durationSec);
            prevPath = nextPath;
        }

        // 3. Final descending sort
        String finalPath = baseOutput + "/final";
        deleteIfExists(fs, new Path(finalPath));

        Job sortJob = Job.getInstance(baseConf, "BDA-P8-PageRank-Sort");
        sortJob.setJarByClass(PageRankDriver.class);
        sortJob.setMapperClass(SortMapper.class);
        sortJob.setReducerClass(SortReducer.class);
        sortJob.setSortComparatorClass(DescendingDoubleComparator.class);
        sortJob.setNumReduceTasks(1);
        sortJob.setMapOutputKeyClass(DoubleWritable.class);
        sortJob.setMapOutputValueClass(Text.class);
        sortJob.setOutputKeyClass(Text.class);
        sortJob.setOutputValueClass(DoubleWritable.class);

        FileInputFormat.addInputPath(sortJob, new Path(prevPath));
        FileOutputFormat.setOutputPath(sortJob, new Path(finalPath));

        return sortJob.waitForCompletion(true) ? 0 : 1;
    }

    public static class NormalizeMapper extends Mapper<LongWritable, Text, Text, Text> {
        private double initialRank;
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void setup(Context context) {
            long n = context.getConfiguration().getLong(CONF_TOTAL_NODES, 1L);
            this.initialRank = 1.0 / (double) n;
        }

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            String[] parts = value.toString().split("\t", -1);
            if (parts.length < 2) {
                return;
            }
            String adj = parts.length >= 3 ? parts[2] : "";
            outKey.set(parts[0]);
            outVal.set(initialRank + "\t" + adj);
            context.write(outKey, outVal);
        }
    }

    private static void deleteIfExists(FileSystem fs, Path path) throws IOException {
        if (fs.exists(path)) {
            fs.delete(path, true);
        }
    }

    public static void main(String[] args) throws Exception {
        int res = ToolRunner.run(new Configuration(), new PageRankDriver(), args);
        System.exit(res);
    }
}
