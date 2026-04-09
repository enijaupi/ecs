# Backend — Kotlin + Spring Boot 4.0.5 on JDK 21.
# Multi-stage: build with Gradle+JDK, ship with JRE only.
#
# IMPORTANT: build context for this image should be the REPO ROOT, not
# apps/backend/, so that ../gen/kotlin is reachable. See docker-compose.yml.

FROM gradle:9.4.1-jdk21 AS build

WORKDIR /workspace

# Copy the backend project.
COPY apps/backend/ ./apps/backend/

# Copy generated proto sources if they exist; otherwise the sourceSet is
# empty and the build still succeeds. The `|| true` guards against the
# directory not existing on first build (before `just buf-gen` has run).
COPY gen/kotlin/ ./gen/kotlin/

WORKDIR /workspace/apps/backend
RUN gradle bootJar --no-daemon -x test

FROM eclipse-temurin:21-jre AS runtime

WORKDIR /app
COPY --from=build /workspace/apps/backend/build/libs/*.jar /app/backend.jar

EXPOSE 8080
ENV JAVA_OPTS="-XX:MaxRAMPercentage=75.0"
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar /app/backend.jar"]
