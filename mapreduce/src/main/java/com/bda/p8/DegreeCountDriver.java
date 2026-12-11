package com.bda.p8;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

import java.io.IOException;

/**
 * MapReduce Job 1: Computes in-degree and out-degree for every node in the directed web graph.
 * Uses a Combiner (DegreeSumCombiner), custom Partitioner (NodeHashPartitioner), and Hadoop Counters.
 */
public class DegreeCountDriver extends Configured implements Tool {

    public enum GraphCounters {
        EDGES_TOTAL,
        MALFORMED_LINES,
        COMMENT_LINES,
        NODES_TOTAL,
        DANGLING_NODES
    }

    public static class DegreeMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private static final Text OUT_DEGREE_ONE = new Text("0\t1");
        private static final Text IN_DEGREE_ONE = new Text("1\t0");

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            String line = value.toString().trim();
            if (line.isEmpty() || line.startsWith("#")) {
                context.getCounter(GraphCounters.COMMENT_LINES).increment(1);
                return;
            }
            String[] parts = line.split("\\s+");
            if (parts.length < 2) {
                context.getCounter(GraphCounters.MALFORMED_LINES).increment(1);
                return;
            }
            String fromNode = parts[0];
            String toNode = parts[1];

            outKey.set(fromNode);
            context.write(outKey, OUT_DEGREE_ONE);

            outKey.set(toNode);
            context.write(outKey, IN_DEGREE_ONE);

            context.getCounter(GraphCounters.EDGES_TOTAL).increment(1);
        }
    }

    /**
     * Combiner pre-aggregates (in, out) degree tuples per node on the map side to cut shuffle volume.
     */
    public static class DegreeCombiner extends Reducer<Text, Text, Text, Text> {
        private final Text outVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            long inSum = 0;
            long outSum = 0;
            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                inSum += Long.parseLong(parts[0]);
                outSum += Long.parseLong(parts[1]);
            }
            outVal.set(inSum + "\t" + outSum);
            context.write(key, outVal);
        }
    }

    public static class DegreeReducer extends Reducer<Text, Text, Text, Text> {
        private final Text outVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            long inSum = 0;
            long outSum = 0;
            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                inSum += Long.parseLong(parts[0]);
                outSum += Long.parseLong(parts[1]);
            }
            context.getCounter(GraphCounters.NODES_TOTAL).increment(1);
            if (outSum == 0) {
                context.getCounter(GraphCounters.DANGLING_NODES).increment(1);
            }
            outVal.set(inSum + "\t" + outSum);
            context.write(key, outVal);
        }
    }

    @Override
    public int run(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: degrees <input_edges_path> <output_degrees_path>");
            return 1;
        }
        Configuration conf = getConf();
        Job job = Job.getInstance(conf, "BDA-P8-DegreeCount");
        job.setJarByClass(DegreeCountDriver.class);

        job.setMapperClass(DegreeMapper.class);
        job.setCombinerClass(DegreeCombiner.class);
        job.setPartitionerClass(NodeHashPartitioner.class);
        job.setReducerClass(DegreeReducer.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        return job.waitForCompletion(true) ? 0 : 1;
    }

    public static void main(String[] args) throws Exception {
        int res = ToolRunner.run(new Configuration(), new DegreeCountDriver(), args);
        System.exit(res);
    }
}
