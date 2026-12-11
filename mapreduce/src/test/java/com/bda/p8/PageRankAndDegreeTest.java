package com.bda.p8;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Counter;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.counters.GenericCounter;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.when;

/**
 * Pure-JVM JUnit 5 unit tests for DegreeCountDriver, NodeHashPartitioner, and PageRankDriver.
 * Runs cleanly on Windows, macOS, and Linux without requiring winutils.exe or a live HDFS cluster.
 */
class PageRankAndDegreeTest {

    @Test
    void testNodeHashPartitionerDeterministicAndBounded() {
        NodeHashPartitioner partitioner = new NodeHashPartitioner();
        Text val = new Text("1\t0");
        int p1 = partitioner.getPartition(new Text("12345"), val, 4);
        int p2 = partitioner.getPartition(new Text("12345"), val, 4);
        assertEquals(p1, p2);
        assertTrue(p1 >= 0 && p1 < 4);
        assertEquals(0, partitioner.getPartition(new Text("12345"), val, 0));
    }

    @Test
    @SuppressWarnings("unchecked")
    void testDegreeMapperCombinerReducer() throws Exception {
        List<String> inputLines = Arrays.asList(
                "# Comment line should be ignored",
                "bad_line_no_target",
                "1\t2",
                "1\t3",
                "2\t3",
                "3\t1",
                "3\t4"
        );

        Map<String, List<Text>> mapOut = new LinkedHashMap<>();
        Counter commentCounter = new GenericCounter();
        Counter malformedCounter = new GenericCounter();
        Counter edgesCounter = new GenericCounter();

        DegreeCountDriver.DegreeMapper mapper = new DegreeCountDriver.DegreeMapper();
        Mapper<LongWritable, Text, Text, Text>.Context mapCtx = Mockito.mock(Mapper.Context.class);
        when(mapCtx.getCounter(DegreeCountDriver.GraphCounters.COMMENT_LINES)).thenReturn(commentCounter);
        when(mapCtx.getCounter(DegreeCountDriver.GraphCounters.MALFORMED_LINES)).thenReturn(malformedCounter);
        when(mapCtx.getCounter(DegreeCountDriver.GraphCounters.EDGES_TOTAL)).thenReturn(edgesCounter);
        doAnswer(inv -> {
            String k = ((Text) inv.getArgument(0)).toString();
            Text v = new Text(((Text) inv.getArgument(1)).toString());
            mapOut.computeIfAbsent(k, x -> new ArrayList<>()).add(v);
            return null;
        }).when(mapCtx).write(any(Text.class), any(Text.class));

        long offset = 0;
        for (String line : inputLines) {
            mapper.map(new LongWritable(offset++), new Text(line), mapCtx);
        }

        assertEquals(1, commentCounter.getValue());
        assertEquals(1, malformedCounter.getValue());
        assertEquals(5, edgesCounter.getValue());

        // Combiner pass
        Map<String, List<Text>> combOut = new LinkedHashMap<>();
        DegreeCountDriver.DegreeCombiner combiner = new DegreeCountDriver.DegreeCombiner();
        Reducer<Text, Text, Text, Text>.Context combCtx = Mockito.mock(Reducer.Context.class);
        doAnswer(inv -> {
            String k = ((Text) inv.getArgument(0)).toString();
            Text v = new Text(((Text) inv.getArgument(1)).toString());
            combOut.computeIfAbsent(k, x -> new ArrayList<>()).add(v);
            return null;
        }).when(combCtx).write(any(Text.class), any(Text.class));

        for (Map.Entry<String, List<Text>> entry : mapOut.entrySet()) {
            combiner.reduce(new Text(entry.getKey()), entry.getValue(), combCtx);
        }

        // Reducer pass
        Map<String, String> degrees = new HashMap<>();
        Counter nodesCounter = new GenericCounter();
        Counter danglingCounter = new GenericCounter();
        DegreeCountDriver.DegreeReducer reducer = new DegreeCountDriver.DegreeReducer();
        Reducer<Text, Text, Text, Text>.Context redCtx = Mockito.mock(Reducer.Context.class);
        when(redCtx.getCounter(DegreeCountDriver.GraphCounters.NODES_TOTAL)).thenReturn(nodesCounter);
        when(redCtx.getCounter(DegreeCountDriver.GraphCounters.DANGLING_NODES)).thenReturn(danglingCounter);
        doAnswer(inv -> {
            degrees.put(((Text) inv.getArgument(0)).toString(), ((Text) inv.getArgument(1)).toString());
            return null;
        }).when(redCtx).write(any(Text.class), any(Text.class));

        for (Map.Entry<String, List<Text>> entry : combOut.entrySet()) {
            reducer.reduce(new Text(entry.getKey()), entry.getValue(), redCtx);
        }

        assertEquals(4, nodesCounter.getValue());
        assertEquals(1, danglingCounter.getValue());
        assertEquals("1\t2", degrees.get("1"));
        assertEquals("1\t1", degrees.get("2"));
        assertEquals("2\t2", degrees.get("3"));
        assertEquals("1\t0", degrees.get("4"));
    }

    @Test
    @SuppressWarnings("unchecked")
    void testPageRankConvergenceWithDanglingNodeMassRedistribution() throws Exception {
        List<String> edges = Arrays.asList("1\t2", "1\t3", "2\t3", "3\t1", "3\t4");

        // Init Mapper -> Reducer
        Map<String, List<Text>> initMapOut = new LinkedHashMap<>();
        PageRankDriver.InitMapper initMapper = new PageRankDriver.InitMapper();
        Mapper<LongWritable, Text, Text, Text>.Context initMapCtx = Mockito.mock(Mapper.Context.class);
        doAnswer(inv -> {
            String k = ((Text) inv.getArgument(0)).toString();
            Text v = new Text(((Text) inv.getArgument(1)).toString());
            initMapOut.computeIfAbsent(k, x -> new ArrayList<>()).add(v);
            return null;
        }).when(initMapCtx).write(any(Text.class), any(Text.class));

        for (String e : edges) {
            initMapper.map(new LongWritable(0), new Text(e), initMapCtx);
        }

        Counter nodesCounter = new GenericCounter();
        Counter danglingCounter = new GenericCounter();
        Map<String, String> state = new LinkedHashMap<>();
        PageRankDriver.InitReducer initReducer = new PageRankDriver.InitReducer();
        Reducer<Text, Text, Text, Text>.Context initRedCtx = Mockito.mock(Reducer.Context.class);
        when(initRedCtx.getCounter(PageRankDriver.PageRankCounters.NODES_TOTAL)).thenReturn(nodesCounter);
        when(initRedCtx.getCounter(PageRankDriver.PageRankCounters.DANGLING_NODES)).thenReturn(danglingCounter);
        doAnswer(inv -> {
            state.put(((Text) inv.getArgument(0)).toString(), ((Text) inv.getArgument(1)).toString());
            return null;
        }).when(initRedCtx).write(any(Text.class), any(Text.class));

        for (Map.Entry<String, List<Text>> entry : initMapOut.entrySet()) {
            initReducer.reduce(new Text(entry.getKey()), entry.getValue(), initRedCtx);
        }

        long totalNodes = nodesCounter.getValue();
        assertEquals(4, totalNodes);
        assertEquals(1, danglingCounter.getValue());

        // Normalize to 1/N
        Map<String, String> normState = new LinkedHashMap<>();
        for (Map.Entry<String, String> entry : state.entrySet()) {
            String[] parts = entry.getValue().split("\t", -1);
            String adj = parts.length >= 2 ? parts[1] : "";
            normState.put(entry.getKey(), (1.0 / totalNodes) + "\t" + adj);
        }

        double danglingMass = (double) danglingCounter.getValue() / totalNodes;
        Map<String, String> current = normState;

        // Run 30 iterations
        for (int iter = 1; iter <= 30; iter++) {
            Map<String, List<Text>> iterMapOut = new LinkedHashMap<>();
            PageRankDriver.IterMapper iterMapper = new PageRankDriver.IterMapper();
            Mapper<LongWritable, Text, Text, Text>.Context iterMapCtx = Mockito.mock(Mapper.Context.class);
            doAnswer(inv -> {
                String k = ((Text) inv.getArgument(0)).toString();
                Text v = new Text(((Text) inv.getArgument(1)).toString());
                iterMapOut.computeIfAbsent(k, x -> new ArrayList<>()).add(v);
                return null;
            }).when(iterMapCtx).write(any(Text.class), any(Text.class));

            for (Map.Entry<String, String> entry : current.entrySet()) {
                iterMapper.map(new LongWritable(0), new Text(entry.getKey() + "\t" + entry.getValue()), iterMapCtx);
            }

            Configuration conf = new Configuration();
            conf.setLong(PageRankDriver.CONF_TOTAL_NODES, totalNodes);
            conf.setDouble(PageRankDriver.CONF_DANGLING_MASS, danglingMass);
            conf.setDouble(PageRankDriver.CONF_DAMPING, PageRankDriver.DAMPING_FACTOR);

            Counter nextDanglingScaled = new GenericCounter();
            Counter l1Scaled = new GenericCounter();
            Map<String, String> nextState = new LinkedHashMap<>();

            PageRankDriver.IterReducer iterReducer = new PageRankDriver.IterReducer();
            Reducer<Text, Text, Text, Text>.Context iterRedCtx = Mockito.mock(Reducer.Context.class);
            when(iterRedCtx.getConfiguration()).thenReturn(conf);
            when(iterRedCtx.getCounter(PageRankDriver.PageRankCounters.DANGLING_MASS_SCALED)).thenReturn(nextDanglingScaled);
            when(iterRedCtx.getCounter(PageRankDriver.PageRankCounters.L1_DELTA_SCALED)).thenReturn(l1Scaled);
            doAnswer(inv -> {
                nextState.put(((Text) inv.getArgument(0)).toString(), ((Text) inv.getArgument(1)).toString());
                return null;
            }).when(iterRedCtx).write(any(Text.class), any(Text.class));

            iterReducer.setup(iterRedCtx);
            for (Map.Entry<String, List<Text>> entry : iterMapOut.entrySet()) {
                iterReducer.reduce(new Text(entry.getKey()), entry.getValue(), iterRedCtx);
            }

            danglingMass = nextDanglingScaled.getValue() / PageRankDriver.SCALE_FACTOR;
            current = nextState;
        }

        double sum = 0.0;
        Map<String, Double> finalRanks = new HashMap<>();
        for (Map.Entry<String, String> entry : current.entrySet()) {
            double r = Double.parseDouble(entry.getValue().split("\t")[0]);
            finalRanks.put(entry.getKey(), r);
            sum += r;
        }
        assertEquals(1.0, sum, 1e-6, "Total PageRank mass must sum to 1.0");
        assertEquals(finalRanks.get("1"), finalRanks.get("4"), 1e-6, "Nodes 1 and 4 receive identical link mass from 3");
        assertTrue(finalRanks.get("3") > finalRanks.get("1")
                && finalRanks.get("4") > finalRanks.get("2"));
    }
}
