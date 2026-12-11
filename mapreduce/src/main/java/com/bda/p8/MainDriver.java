package com.bda.p8;

import org.apache.hadoop.util.ProgramDriver;

/**
 * Unified entry point for all BDA P8 MapReduce jobs.
 */
public class MainDriver {
    public static void main(String[] args) {
        int exitCode = 1;
        ProgramDriver pgd = new ProgramDriver();
        try {
            pgd.addClass("degrees", DegreeCountDriver.class,
                    "Compute in-degree and out-degree for every page (uses Combiner, Partitioner & Counters).");
            pgd.addClass("pagerank", PageRankDriver.class,
                    "Run full iterative PageRank (init + K iterations + descending sort).");
            exitCode = pgd.run(args);
        } catch (Throwable e) {
            e.printStackTrace();
        }
        System.exit(exitCode);
    }
}
