package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: byte index directly accesses array without bounds check.
     * Test intent: enumerate primitive_index_type factor with byte.
     */
    public int case1(byte index) {
        int[] values = {1, 2, 3};
        return values[index]; //CODECHECK_FLAG
    }
}

