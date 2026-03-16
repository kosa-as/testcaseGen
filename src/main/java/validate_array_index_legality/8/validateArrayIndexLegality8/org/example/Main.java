package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: index is mutated after check and before access.
     * Test intent: cover check_then_index_mutation factor.
     */
    public int case8(int index) {
        int[] values = {1, 2, 3};
        if (index >= 0 && index < values.length) {
            index++;
            return values[index]; //CODECHECK_FLAG
        }
        return -1;
    }
}

