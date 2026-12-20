---
title: Spring Boot topics summary
topic: java-spring
source_type: my-notes
note_kind: summary
source_file: studynotes/spring-boot-topics-summary.md
---

# Spring Boot Topics — Summary

A topic-by-topic overview of Spring Boot, written as study notes. Each section says what the topic is for and the main things to know.

## 1. Introduction
- **Microservices:** small services, each doing one job and talking over HTTP or messages.
- **Spring Boot:** a layer on Spring that gives you a runnable app with sensible defaults.
- **Starters:** bundles of dependencies for one purpose (web, data, security).
- **Auto-configuration:** Boot configures beans based on what is on the classpath.
- **Component scan:** Boot finds your `@Component`, `@Service`, `@Repository` and `@Controller` classes under the main package.

## 2. Quick start and bootstrapping
- Prerequisites: a JDK and a build tool (Maven or Gradle).
- The **Spring Initializer** generates a project skeleton with the dependencies you pick.
- A **main method** calls `SpringApplication.run()`, which starts the embedded server.
- An **executable JAR** runs with `java -jar`. The Spring Boot CLI is an alternative way to run scripts quickly.

## 3. Deploying to Tomcat
- To deploy as a WAR, extend `SpringBootServletInitializer`, set the main class, and change the packaging from JAR to WAR.
- Deploy the WAR into an external Tomcat server.

## 4. Build systems and dependencies
- A **parent POM** (Maven) or Gradle plugin manages versions, so starters need no version numbers.
- Use the starter POM for each feature rather than individual libraries.

## 5. Code structure
- Put the main class in a root package so component scanning finds everything below it.
- A typical layout separates controllers, services, repositories and models.
- Avoid the default package, because scanning cannot find classes in it.

## 6. Beans and dependency injection
- Spring creates and wires **beans**. Prefer constructor injection, because it makes dependencies explicit and easy to test.

## 7. Runners
- `ApplicationRunner` and `CommandLineRunner` run code once after the context starts, for example to load seed data.

## 8. Configuration properties
- Properties come from `application.properties`, `application.yml`, environment variables and command-line arguments. Later sources override earlier ones.
- `@Value` injects a single property. `@ConfigurationProperties` binds a group of them.
- **Profiles** (`spring.profiles.active`) switch settings per environment, such as dev and prod.

## 9. Logging
- Boot uses Logback by default. You set levels per package and choose console or file output.
- Use a `logback-spring.xml` file for custom formats and rolling files.

## 10. RESTful web services
- `@RestController` returns data directly, not views.
- Map HTTP verbs to methods: `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping`.
- Read input with `@PathVariable`, `@RequestParam` and `@RequestBody`.

## 11. Exception handling
- `@ControllerAdvice` with `@ExceptionHandler` turns exceptions into consistent error responses across all controllers.

## 12. Interceptors and servlet filters
- A **filter** runs on every servlet request, before Spring MVC, for things like logging or auth headers.
- An **interceptor** runs around controller handlers and can see which handler will run.

## 13. Server port
- Set `server.port` for a fixed port, or use `0` for a random free port (useful in tests).

## 14. RestTemplate
- `RestTemplate` calls other HTTP services with GET, POST, PUT and DELETE. Modern code often uses `WebClient` instead.

## 15. File handling
- Upload with `MultipartFile`. Download by returning a `Resource` with a `Content-Disposition` header.
- Validate size and type before saving.

## 16. Server-side templates (Thymeleaf)
- Thymeleaf renders HTML on the server. A `@Controller` returns a template name, and the model fills in the page.

## 17. Consuming REST services
- A front-end app (for example AngularJS) calls the API with JSON over HTTP.

## 18. CORS
- Browsers block cross-origin calls unless the server allows them. Enable CORS per controller with `@CrossOrigin`, or set a global configuration.

## 19. Internationalization
- Put messages in `messages.properties` files per language. A `LocaleResolver` picks the language, and a `MessageSource` looks up the text.

## 20. Scheduling
- `@EnableScheduling` with `@Scheduled` runs tasks on a **fixed rate**, a **fixed delay**, or a **cron expression**.

## 21. HTTPS
- Create a certificate (self-signed for development), then configure the keystore and enable HTTPS in properties.

## 22. Microservice infrastructure (Spring Cloud)
- **Eureka server:** a service registry. Services register themselves, and clients find them by name.
- **Zuul:** a gateway that proxies and routes requests to services.
- **Config server and client:** keep configuration in one place and load it at startup.
- Note: Zuul and Hystrix are older Netflix components. Spring Cloud Gateway and Resilience4j are the current replacements.

## 23. Monitoring
- **Actuator:** exposes health, metrics and info endpoints.
- **Admin server and client:** a dashboard for monitoring several Boot apps.
- **Swagger (OpenAPI):** generates interactive API documentation.
- **Tracing:** Sleuth adds trace IDs to logs, and Zipkin shows the call path across services.

## 24. Packaging and deployment
- **Docker:** write a Dockerfile, or use the build plugins to create an image from the JAR.

## 25. Database and migrations
- **Flyway:** versioned SQL scripts applied in order, so every environment has the same schema.
- **Database connections:** H2 for tests, MySQL or PostgreSQL for real use, Redis for caching, and `JdbcTemplate` for plain SQL.
- **Multiple data sources:** each needs its own `DataSource` bean and a clear choice of primary.

## 26. Other integrations
- **Email:** `JavaMailSender` sends mail.
- **WebSockets:** two-way messaging between browser and server.
- **Batch:** processes large jobs in chunks (read, process, write).
- **Kafka:** producers send messages and consumers receive them.
- **SMS and voice:** sent through a provider API.

## 27. Testing
- **Mockito:** replaces dependencies with mocks, so a unit test checks one class.
- **MockMvc:** tests a REST controller without starting the full server.

## 28. Security
- Securing a web app: add Spring Security, define which URLs need login, and set up login and logout.
- **OAuth2 with JWT:** an authorization server issues tokens, and a resource server checks them on each request.
- **Google sign-in:** OAuth2 login with a Google account.

## 29. Cloud
- Connecting to a managed database such as Google Cloud SQL, with credentials kept out of source code.

## Key takeaway
Spring Boot is Spring with defaults. You start with a starter, let auto-configuration wire the parts, and override only what you need in properties or code.
