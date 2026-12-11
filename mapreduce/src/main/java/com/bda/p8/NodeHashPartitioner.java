package com.bda.p8;

import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Partitioner;

/**
 * Deterministic hash partitioner for node IDs so related records distribute evenly across reducers.
 */
public class NodeHashPartitioner extends Partitioner<Text, Text> {
    @Override
    public int getPartition(Text key, Text value, int numPartitions) {
        if (numPartitions <= 0) {
            return 0;
        }
        return (key.toString().hashCode() & Integer.MAX_VALUE) % numPartitions;
    }
}
