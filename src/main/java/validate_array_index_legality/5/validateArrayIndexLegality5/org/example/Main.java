package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: only checks upper bound and misses lower bound check.
     * Test intent: cover missing_lower_bound_check factor.
     */
    public int case5(int index) {
        int[] values = {1, 2, 3};
        if (index < values.length) {
            return values[index]; //CODECHECK_FLAG
        }
        return -1;
    }
}

