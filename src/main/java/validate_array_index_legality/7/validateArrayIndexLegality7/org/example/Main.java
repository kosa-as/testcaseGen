package org.example;

public class Main {

    /**
     * Violates spec: array access must validate index legality.
     * Violation point: allows index equal to length.
     * Test intent: cover off_by_one_upper_bound factor.
     */
    public int case7(int index) {
        int[] values = {1, 2, 3};
        if (index >= 0 && index <= values.length) {
            return values[index]; //CODECHECK_FLAG
        }
        return -1;
    }
}

