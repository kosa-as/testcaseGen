package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: only checks lower bound and misses upper bound check.
     * Test intent: cover missing_upper_bound_check factor.
     */
    public int case6(int index) {
        int[] values = {1, 2, 3};
        if (index >= 0) {
            return values[index]; //CODECHECK_FLAG
        }
        return -1;
    }
}

