# Build stage: compile and test with Maven
FROM maven:3.9.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY app/pom.xml .
RUN mvn -q dependency:go-offline
COPY app/src ./src
RUN mvn -q clean package

# Runtime stage: small JRE image, non-root user
FROM eclipse-temurin:17-jre-alpine
RUN addgroup -S app && adduser -S app -G app
WORKDIR /app
COPY --from=build /build/target/app.jar app.jar
USER app
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]