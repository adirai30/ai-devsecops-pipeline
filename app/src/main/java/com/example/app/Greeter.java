package com.example.app;

public final class Greeter {

    private Greeter() {}

    public static String greet(String name) {
        if (name == null || name.isBlank()) {
            return "Hello, World!";
        }
        // Keep only letters, digits and spaces so the value is safe to put in JSON
        String cleaned = name.trim().replaceAll("[^\\p{L}\\p{N} ]", "");
        return cleaned.isEmpty() ? "Hello, World!" : "Hello, " + cleaned + "!";
    }
}