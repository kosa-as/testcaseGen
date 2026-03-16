package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: char index directly accesses array without bounds check.
     * Test intent: enumerate primitive_index_type factor with char.
     */
    public int case4(char index) {
        int[] values = {1, 2, 3};
        return values[index]; //CODECHECK_FLAG
    }
}

