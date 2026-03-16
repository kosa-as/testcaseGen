package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: validates i but accesses j.
     * Test intent: cover mismatched_index_validation_target factor.
     */
    public int case9(int i, int j) {
        int[] values = {1, 2, 3};
        if (i >= 0 && i < values.length) {
            return values[j]; //CODECHECK_FLAG
        }
        return -1;
    }
}

