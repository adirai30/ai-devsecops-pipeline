package com.example.app;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class GreeterTest {

    @Test
    void greetsByName() {
        assertEquals("Hello, Aditya!", Greeter.greet("Aditya"));
    }

    @Test
    void defaultsWhenNameMissing() {
        assertEquals("Hello, World!", Greeter.greet(null));
    }

    @Test
    void defaultsWhenNameBlank() {
        assertEquals("Hello, World!", Greeter.greet("   "));
    }

    @Test
    void removesUnsafeCharacters() {
        assertEquals("Hello, scriptalert1script!", Greeter.greet("<script>alert(1)</script>"));
    }
}