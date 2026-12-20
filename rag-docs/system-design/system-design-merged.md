---
title: System Design — Merged
topic: system-design
note_kind: study-notes
source_type: my-notes
source_file: studynotes/system-design-merged.md
---

# System Design — Merged

# Part 1 — System design learning path

A suggested order for learning system design, from basics to interview practice.

## Stage 1: Foundations

- How the web works: DNS, HTTP/HTTPS, TCP vs UDP, what happens when you type a URL.
- Client–server model, APIs (REST, gRPC), JSON.
- Databases: SQL vs NoSQL, indexes, transactions (ACID).

## Stage 2: Building blocks

Load balancers, caches, CDNs, message queues, replication, sharding, consistent hashing, rate limiting. For each: what problem it solves, how it fails, what it costs.

## Stage 3: Distributed-systems ideas

CAP and PACELC, consistency models, consensus (Raft), idempotency, retries and backoff, circuit breakers, event-driven architecture.

## Stage 4: Case studies

Practise full designs: URL shortener, rate limiter, chat app, news feed, notification system, video streaming, ride sharing, web crawler, distributed key-value store. For each, follow the same steps: requirements → estimates → API → architecture → data model → deep dives → trade-offs.

## Stage 5: Mock interviews

Timebox 45 minutes, talk aloud, draw diagrams, and ask for feedback on structure and trade-off reasoning, not just the final diagram.

## Types of resources that work well

- Visual explainers and newsletters with diagrams for quick concept refreshers.
- A structured course or book that works through case studies end to end.
- Engineering blogs from large tech companies for real-world architectures.
- Open-source "system design primer" style repositories for broad checklists.

---

# Part 2 — Building blocks and trade-offs

## Key qualities

- **Scalability**: handle more load by adding resources.
- **Availability**: the share of time the system works (99.9 % ≈ 8.8 hours of downtime a year; 99.99 % ≈ 53 minutes).
- **Latency**: time for one request. **Throughput**: requests handled per second. You can have high throughput with high latency (a slow but wide pipeline).
- **Reliability**: the system keeps doing the right thing despite failures.

## CAP theorem

When a **network partition** happens, a distributed data store must choose:
- **Consistency** — every read sees the latest write (some requests fail), or
- **Availability** — every request gets an answer (possibly stale).

Partitions can't be ruled out, so the real choice is CP vs AP during a partition. A bank balance leans CP; a social media like-count leans AP. **PACELC** adds: *else* (no partition), choose between latency and consistency.

## Building blocks

| Block | What it does | Notes |
| --- | --- | --- |
| Load balancer | Spreads requests across servers | Algorithms: round robin, least connections, consistent hashing; health checks remove dead servers |
| Database | Stores data durably | SQL for relations/transactions; NoSQL for flexible schemas and easy horizontal scale |
| Cache | Keeps hot data in memory | Redis/Memcached; huge latency win; must handle invalidation |
| CDN | Serves static files from edge locations near users | Images, JS, CSS, video |
| Message queue | Decouples producers and consumers | Kafka, RabbitMQ, SQS; absorbs spikes, enables async work |
| Rate limiter | Caps requests per client | Token bucket, leaky bucket, sliding window |
| Index | Speeds lookups at the cost of slower writes | B-tree for ranges, hash for equality |
| Proxy | Forward proxy acts for clients; reverse proxy sits in front of servers | Reverse proxies do TLS, caching, routing |

## Caching

- **Cache-aside** (lazy loading): app checks cache → on miss reads DB and fills cache. Most common.
- **Read-through**: the cache itself loads from the DB on a miss.
- **Write-through**: write to cache and DB together — consistent, slower writes.
- **Write-back (write-behind)**: write to cache, flush to DB later — fast, risk of loss.
- **Eviction policies**: LRU (least recently used), LFU (least frequently used), FIFO, TTL expiry.
- Problems: stale data, **thundering herd** (many misses at once after expiry), cache penetration (requests for keys that never exist — use a Bloom filter or cache negatives).

## Scaling data

- **Replication**: copies of data on several nodes — leader/follower for read scaling and failover.
- **Sharding (partitioning)**: split data across nodes by a key. Range-based (easy range queries, risk of hot spots) vs hash-based (even spread, range queries harder).
- **Consistent hashing**: nodes and keys sit on a hash ring; adding/removing a node only moves the keys next to it. Virtual nodes even out the load.

## Coordination and reliability techniques

| Technique | Purpose |
| --- | --- |
| Consensus (Raft, Paxos) | Nodes agree on one value / leader despite failures |
| Heartbeats | Detect dead nodes |
| Checksums | Detect corrupted data |
| Service discovery | Find healthy instances by name |
| Bloom filter | Fast "definitely not present / maybe present" check using little memory |
| Gossip protocol | Nodes spread state to random peers until everyone knows |

## Classic trade-offs

| Choice | Option A | Option B |
| --- | --- | --- |
| Scaling | Vertical: bigger machine, simple, has a ceiling | Horizontal: more machines, near-unlimited, more complex |
| Consistency | Strong: always latest, slower | Eventual: fast and available, briefly stale |
| Services | Stateful: keeps session data, harder to scale | Stateless: any instance serves any request |
| Database | SQL: schemas, joins, ACID | NoSQL: flexible, scales out, weaker joins |
| APIs | REST: simple, cacheable, human-readable | RPC/gRPC: fast binary, strict contracts, great service-to-service |
| Communication | Synchronous: simple, caller waits | Asynchronous: decoupled, resilient, harder to debug |
| Processing | Batch: high throughput, delayed | Stream: low latency, more complex |
| Real-time updates | Long polling: works everywhere | WebSockets: true two-way, persistent connection (SSE for server→client only) |
| Schema | Normalised: no duplication, more joins | Denormalised: fast reads, duplicated data |
| Transport | TCP: reliable, ordered | UDP: fast, no guarantees (video calls, games) |

## Architectural styles

- **Client–server**: clients request, servers respond.
- **Monolith**: one deployable — simple to start.
- **Microservices**: small independent services — independent scaling and deployment, at the cost of network calls, distributed data and operational complexity.
- **Event-driven**: components react to events on a broker.
- **Serverless**: functions run on demand; no servers to manage, cold starts and limits.
- **Peer-to-peer**: nodes act as both clients and servers.

## How to approach a design question

1. Clarify functional and non-functional requirements.
2. Estimate scale (users, requests/sec, storage).
3. Define the API.
4. Sketch the high-level architecture.
5. Design the data model and storage.
6. Deep-dive into bottlenecks: caching, sharding, queues.
7. Discuss failures, monitoring and trade-offs.

---

# Part 3 — System design concepts (30)

**How to read this:** each concept has *What*, *Why it matters*, a *Real-world example*, and the matching *AWS service* (handy for AWS certs).

---

## The big picture: one request's journey

```
User → DNS lookup → CDN (static files) → API Gateway / Reverse Proxy (auth, rate limit)
     → Load Balancer → App servers (horizontally scaled, microservices)
     → Cache (Redis) → Database (primary + read replicas, sharded)
     → Message Queue → background workers   |   Blob storage (S3) for files
```

---

## Part 1 — Basics: how a client reaches a server

### 1. Client-Server Architecture
- **What:** A client (browser, mobile app) sends a request. A server that is always running processes it and sends back a response.
- **Why:** Almost every system design starts from this.
- **Example:** A React app calls `GET /books` on an Express server, which returns JSON.

### 2. IP Address
- **What:** A unique address for a machine on a network, similar to a phone number.
- **Problem:** People can't remember IPs, and they change when you migrate servers. DNS solves this.

### 3. DNS (Domain Name System)
- **What:** Turns `example.com` into an IP address. The browser asks DNS first and then connects to that IP.
- **Try it:** `ping google.com` shows the IP it resolves to.
- **AWS:** Route 53

### 4. Proxy vs Reverse Proxy
| | Forward Proxy | Reverse Proxy |
|---|---|---|
| Sits in front of | Clients | Servers |
| Hides | The client's IP | The servers' IPs |
| Used for | Privacy, corporate filtering, VPN-style access | Security, DDoS filtering, load balancing, SSL termination |
- **Example:** NGINX in front of your Node app.

### 5. Latency
- **What:** The round-trip delay between client and server. Physical distance is the main cause (e.g., NY ↔ India).
- **Fix:** Deploy to several data centers or regions and use CDNs so users connect to the nearest one.
- **AWS:** Multi-region deployments, CloudFront

### 6. HTTP / HTTPS
- **HTTP:** The request/response protocol. A request has a method, headers and an optional body. A response has a status code, headers and a body.
- **HTTPS:** HTTP encrypted with SSL/TLS, so passwords and card numbers can't be read in transit.
- **AWS:** ACM (certificates) on an ALB or CloudFront

---

## Part 2 — APIs

### 7. APIs
- **What:** A contract that lets a client use a server without knowing how it works inside. Usually returns JSON.

### 8. REST
- **What:** Resource-based URLs (`/users`, `/orders/42`) with standard methods: GET (read), POST (create), PUT/PATCH (update), DELETE (remove).
- **Key rule:** Stateless. Every request carries everything the server needs.
- **Pros:** Simple, scalable, cacheable. **Cons:** Over-fetching, or needing several calls for related data.

### 9. GraphQL
- **What:** One endpoint where the client asks for exactly the fields it needs (introduced by Facebook in 2015).
- **Example:** User + profile + posts takes 3 REST calls but only 1 GraphQL query.
- **Cons:** More work on the server, and caching is harder.
- **AWS:** AppSync

---

## Part 3 — Databases & scaling

### 10. Databases
- **Why:** Memory is fine for tiny data. Real data needs durable, queryable storage.

### 11. SQL vs NoSQL
| SQL | NoSQL |
|---|---|
| Tables with a fixed schema | Flexible schema |
| ACID transactions | Scales horizontally with ease |
| MySQL, PostgreSQL | Key-value (Redis), Document (MongoDB), Graph (Neo4j), Wide-column (Cassandra) |
| Banking, orders | Feeds, recommendations, sessions |
- **Real systems often use both:** SQL for orders, NoSQL for recommendations.
- **AWS:** RDS/Aurora (SQL), DynamoDB (NoSQL)

### 12. Vertical Scaling (scale UP)
- **What:** Give one machine more CPU, RAM or disk.
- **Cons:** There's a hardware ceiling, cost rises sharply at the top end, and it's a **single point of failure**.
- **AWS:** Move from t3.micro to m5.4xlarge

### 13. Horizontal Scaling (scale OUT)
- **What:** Add more machines that share the work.
- **Pros:** Fault tolerant (others take over if one fails) and uses cheap commodity machines.
- **New problem:** Which server should the client talk to? A load balancer answers that.
- **AWS:** EC2 Auto Scaling Groups

### 14. Load Balancers
- **What:** Spread traffic across servers and skip unhealthy ones (via health checks).
- **Algorithms:**
  - **Round Robin:** Servers take turns.
  - **Least Connections:** Send to the server with the fewest active connections.
  - **IP Hash:** The same client always goes to the same server ("sticky" sessions).
- **AWS:** ALB (layer 7, HTTP), NLB (layer 4, TCP)

### 15. Database Indexing
- **What:** A lookup structure (like a book's index) that points straight to rows, so the database doesn't scan the whole table.
- **Index:** Primary keys, foreign keys, and columns used in WHERE / JOIN / ORDER BY.
- **Trade-off:** Reads get faster, but INSERT, UPDATE and DELETE get slower. Only index the columns you actually query.
- **Example:** `CREATE INDEX idx_users_email ON users(email);`

### 16. Replication
- **What:** One **primary** handles writes and copies them to **read replicas**, which handle SELECTs.
- **Pros:** More read throughput, and high availability because a replica can be promoted if the primary dies.
- **Watch out:** Replication lag means a replica can briefly return stale data.
- **AWS:** RDS Read Replicas, Multi-AZ

### 17. Sharding (horizontal partitioning)
- **What:** Split the **rows** across several databases using a **shard key** (e.g., `user_id % 4`).
- **Pros:** Each database handles less load. **Cons:** Cross-shard queries and joins are hard, and a bad key creates "hot" shards.
- **AWS:** DynamoDB partitions data automatically by partition key

### 18. Vertical Partitioning
- **What:** Split a table by **columns** according to how they're used.
- **Example:** `User` becomes `User_Profile` + `User_Login` + `User_Billing`.
- **Pro:** Queries read fewer columns, so there's less disk I/O.

### 19. Caching
- **What:** Keep hot data in memory so you don't hit the database every time.
- **Cache-aside pattern:**
  1. Check the cache. On a hit, return it.
  2. On a miss, read from the database, write the result to the cache, then return it.
- **TTL (time-to-live):** Expires entries so stale data gets refreshed.
- **Tools:** Redis, Memcached. **AWS:** ElastiCache, DAX (for DynamoDB)

### 20. Denormalization
- **What:** Deliberately duplicate data into one table to avoid expensive JOINs.
- **Trade-off:** Reads get faster, but you use more storage and updates get more complex. Best for **read-heavy** systems.
- **Example:** A `UserOrders` table that stores the user name next to each order.

### 21. CAP Theorem
- **The rule:** A distributed system can guarantee only 2 of these 3: **C**onsistency (everyone sees the same data), **A**vailability (every request gets a response) and **P**artition tolerance (it keeps working when the network splits).
- **Since partitions always happen, the real choice is CP or AP:**
  - **CP:** Banking, inventory (correctness matters most)
  - **AP:** Social feeds, likes (being up matters most), e.g., Cassandra, DynamoDB
- **Eventual consistency:** A write is acknowledged right away, then spreads to replicas, and they all converge over time.

### 22. Blob Storage
- **What:** Stores big unstructured files (images, video, PDFs) in buckets, and each object gets a URL.
- **Pros:** Scales to petabytes, pay-as-you-go, replicated automatically.
- **Rule:** Don't put large files in your database. Store them in S3 and keep the URL in the database.
- **AWS:** S3

### 23. CDN (Content Delivery Network)
- **What:** Edge servers around the world cache static content (HTML, JS, CSS, images, video) close to users.
- **Example:** A user in India streams a video hosted in California from a nearby Indian edge node.
- **AWS:** CloudFront (often with S3 as the origin)

---

## Part 4 — Real-time & communication

### 24. WebSockets
- **Problem:** With plain HTTP the client has to keep polling ("anything new?"), and most answers are empty, which wastes bandwidth.
- **What:** One persistent, **two-way** connection that lets the server push updates instantly.
- **Use for:** Chat, live stock prices, multiplayer games.
- **AWS:** API Gateway WebSocket APIs

### 25. Webhooks
- **What:** Server-to-server push. A provider sends an HTTP POST to your URL when an event happens.
- **Examples:** Stripe → "payment succeeded". GitHub push → triggers CI/CD (Jenkins / GitHub Actions).
- **WebSocket vs Webhook:** A WebSocket is a live connection to a client. A webhook is a one-off callback between servers.

### 26. Microservices
- **Monolith problem:** One codebase. One bug or a risky deploy can take down everything.
- **Microservices:** Small independent services with one job each, their **own database**, and independent scaling and deploys.
- **They talk via:** APIs (synchronous) or message queues (asynchronous).
- **AWS:** ECS/EKS, Lambda

### 27. Message Queues
- **What:** A producer puts a message on a queue, and a consumer processes it later (**asynchronous**).
- **Example:** The checkout service drops an "order placed" message and the payment and email services pick it up.
- **Pros:** Decoupled services, absorbs traffic spikes, keeps messages safe if a consumer is down.
- **Tools:** Kafka, RabbitMQ. **AWS:** SQS (queue), SNS (pub/sub), Kinesis/MSK (streams)

### 28. Rate Limiting
- **What:** Caps requests per client in a time window (e.g., 100 requests/min). Going over returns **HTTP 429 Too Many Requests**.
- **Algorithms:**
  - **Fixed Window:** Count per minute. Simple, but allows bursts at window edges.
  - **Sliding Window:** Smooths out those edge bursts.
  - **Token Bucket:** Tokens refill at a fixed rate and each request spends one. Allows controlled bursts.
- **AWS:** API Gateway throttling, WAF rate-based rules

### 29. API Gateway
- **What:** The single front door for microservices. It handles **auth, rate limiting, logging, monitoring and routing**.
- **Flow:** Client → Gateway (validate) → the right service → response.
- **Tools:** NGINX, Kong. **AWS:** API Gateway

### 30. Idempotency
- **What:** Sending the same request twice has the same effect as sending it once.
- **Why:** Retries, double-clicks and refreshes could otherwise charge a card twice.
- **How:** The client sends a unique **idempotency key**. The server checks whether it has seen that key: if so, it returns the stored result; if not, it processes the request and saves the key.
- **Note:** GET, PUT and DELETE are idempotent by design. POST is not, so it needs a key.

---

## Quick recall sheet
| Problem | Concept / tool |
|---|---|
| Can't remember IPs | DNS |
| Hide or protect servers | Reverse proxy |
| One server too small | Vertical, then horizontal scaling |
| Spread traffic | Load balancer |
| Slow queries | Index, cache, denormalize |
| Too many reads | Read replicas + cache |
| Too much data or too many writes | Sharding |
| Big files | Blob storage (S3) |
| Far-away users | CDN / multi-region |
| Real-time to client | WebSockets |
| Event notification between servers | Webhooks |
| Slow or fragile service calls | Message queue |
| Abuse or traffic spikes | Rate limiting (429) |
| Many services, one entry point | API gateway |
| Duplicate payments | Idempotency key |
| Consistency vs availability | CAP theorem |

---

# Part 4 — System design notes

### The big picture: one request's journey

```
User → DNS lookup → CDN (static files) → API Gateway / Reverse Proxy (auth, rate limit)
     → Load Balancer → App servers (horizontally scaled, microservices)
     → Cache (Redis) → Database (primary + read replicas, sharded)
     → Message Queue → background workers   |   Blob storage (S3) for files
```

---

### Group A — Basics: how a client reaches a server

#### 1. Client-Server Architecture
- **What:** A client (browser, mobile app) sends a request. A server that is always running processes it and sends back a response.
- **Why:** Almost every system design starts from this.
- **Example:** A React app calls `GET /books` on an Express server, which returns JSON.

#### 2. IP Address
- **What:** A unique address for a machine on a network, similar to a phone number.
- **Problem:** People can't remember IPs, and they change when you migrate servers. DNS solves this.

#### 3. DNS (Domain Name System)
- **What:** Turns `example.com` into an IP address. The browser asks DNS first and then connects to that IP.
- **Try it:** `ping google.com` shows the IP it resolves to.
- **AWS:** Route 53

#### 4. Proxy vs Reverse Proxy
| | Forward Proxy | Reverse Proxy |
|---|---|---|
| Sits in front of | Clients | Servers |
| Hides | The client's IP | The servers' IPs |
| Used for | Privacy, corporate filtering, VPN-style access | Security, DDoS filtering, load balancing, SSL termination |
- **Example:** NGINX in front of your Node app.

#### 5. Latency
- **What:** The round-trip delay between client and server. Physical distance is the main cause (e.g., NY ↔ India).
- **Fix:** Deploy to several data centers or regions and use CDNs so users connect to the nearest one.
- **AWS:** Multi-region deployments, CloudFront

#### 6. HTTP / HTTPS
- **HTTP:** The request/response protocol. A request has a method, headers and an optional body. A response has a status code, headers and a body.
- **HTTPS:** HTTP encrypted with SSL/TLS, so passwords and card numbers can't be read in transit.
- **AWS:** ACM (certificates) on an ALB or CloudFront

---

### Group B — APIs

#### 7. APIs
- **What:** A contract that lets a client use a server without knowing how it works inside. Usually returns JSON.

#### 8. REST
- **What:** Resource-based URLs (`/users`, `/orders/42`) with standard methods: GET (read), POST (create), PUT/PATCH (update), DELETE (remove).
- **Key rule:** Stateless. Every request carries everything the server needs.
- **Pros:** Simple, scalable, cacheable. **Cons:** Over-fetching, or needing several calls for related data.

#### 9. GraphQL
- **What:** One endpoint where the client asks for exactly the fields it needs (introduced by Facebook in 2015).
- **Example:** User + profile + posts takes 3 REST calls but only 1 GraphQL query.
- **Cons:** More work on the server, and caching is harder.
- **AWS:** AppSync

---

### Group C — Databases and scaling

#### 10. Databases
- **Why:** Memory is fine for tiny data. Real data needs durable, queryable storage.

#### 11. SQL vs NoSQL
| SQL | NoSQL |
|---|---|
| Tables with a fixed schema | Flexible schema |
| ACID transactions | Scales horizontally with ease |
| MySQL, PostgreSQL | Key-value (Redis), Document (MongoDB), Graph (Neo4j), Wide-column (Cassandra) |
| Banking, orders | Feeds, recommendations, sessions |
- **Real systems often use both:** SQL for orders, NoSQL for recommendations.
- **AWS:** RDS/Aurora (SQL), DynamoDB (NoSQL)

#### 12. Vertical Scaling (scale UP)
- **What:** Give one machine more CPU, RAM or disk.
- **Cons:** There's a hardware ceiling, cost rises sharply at the top end, and it's a **single point of failure**.
- **AWS:** Move from t3.micro to m5.4xlarge

#### 13. Horizontal Scaling (scale OUT)
- **What:** Add more machines that share the work.
- **Pros:** Fault tolerant (others take over if one fails) and uses cheap commodity machines.
- **New problem:** Which server should the client talk to? A load balancer answers that.
- **AWS:** EC2 Auto Scaling Groups

#### 14. Load Balancers
- **What:** Spread traffic across servers and skip unhealthy ones (via health checks).
- **Algorithms:**
  - **Round Robin:** Servers take turns.
  - **Least Connections:** Send to the server with the fewest active connections.
  - **IP Hash:** The same client always goes to the same server ("sticky" sessions).
- **AWS:** ALB (layer 7, HTTP), NLB (layer 4, TCP)

#### 15. Database Indexing
- **What:** A lookup structure (like a book's index) that points straight to rows, so the database doesn't scan the whole table.
- **Index:** Primary keys, foreign keys, and columns used in WHERE / JOIN / ORDER BY.
- **Trade-off:** Reads get faster, but INSERT, UPDATE and DELETE get slower. Only index the columns you actually query.
- **Example:** `CREATE INDEX idx_users_email ON users(email);`

#### 16. Replication
- **What:** One **primary** handles writes and copies them to **read replicas**, which handle SELECTs.
- **Pros:** More read throughput, and high availability because a replica can be promoted if the primary dies.
- **Watch out:** Replication lag means a replica can briefly return stale data.
- **AWS:** RDS Read Replicas, Multi-AZ

#### 17. Sharding (horizontal partitioning)
- **What:** Split the **rows** across several databases using a **shard key** (e.g., `user_id % 4`).
- **Pros:** Each database handles less load. **Cons:** Cross-shard queries and joins are hard, and a bad key creates "hot" shards.
- **AWS:** DynamoDB partitions data automatically by partition key

#### 18. Vertical Partitioning
- **What:** Split a table by **columns** according to how they're used.
- **Example:** `User` becomes `User_Profile` + `User_Login` + `User_Billing`.
- **Pro:** Queries read fewer columns, so there's less disk I/O.

#### 19. Caching
- **What:** Keep hot data in memory so you don't hit the database every time.
- **Cache-aside pattern:**
  1. Check the cache. On a hit, return it.
  2. On a miss, read from the database, write the result to the cache, then return it.
- **TTL (time-to-live):** Expires entries so stale data gets refreshed.
- **Tools:** Redis, Memcached. **AWS:** ElastiCache, DAX (for DynamoDB)

#### 20. Denormalization
- **What:** Deliberately duplicate data into one table to avoid expensive JOINs.
- **Trade-off:** Reads get faster, but you use more storage and updates get more complex. Best for **read-heavy** systems.
- **Example:** A `UserOrders` table that stores the user name next to each order.

#### 21. CAP Theorem
- **The rule:** A distributed system can guarantee only 2 of these 3: **C**onsistency (everyone sees the same data), **A**vailability (every request gets a response) and **P**artition tolerance (it keeps working when the network splits).
- **Since partitions always happen, the real choice is CP or AP:**
  - **CP:** Banking, inventory (correctness matters most)
  - **AP:** Social feeds, likes (being up matters most), e.g., Cassandra, DynamoDB
- **Eventual consistency:** A write is acknowledged right away, then spreads to replicas, and they all converge over time.

#### 22. Blob Storage
- **What:** Stores big unstructured files (images, video, PDFs) in buckets, and each object gets a URL.
- **Pros:** Scales to petabytes, pay-as-you-go, replicated automatically.
- **Rule:** Don't put large files in your database. Store them in S3 and keep the URL in the database.
- **AWS:** S3

#### 23. CDN (Content Delivery Network)
- **What:** Edge servers around the world cache static content (HTML, JS, CSS, images, video) close to users.
- **Example:** A user in India streams a video hosted in California from a nearby Indian edge node.
- **AWS:** CloudFront (often with S3 as the origin)

---

### Group D — Real-time and communication

#### 24. WebSockets
- **Problem:** With plain HTTP the client has to keep polling ("anything new?"), and most answers are empty, which wastes bandwidth.
- **What:** One persistent, **two-way** connection that lets the server push updates instantly.
- **Use for:** Chat, live stock prices, multiplayer games.
- **AWS:** API Gateway WebSocket APIs

#### 25. Webhooks
- **What:** Server-to-server push. A provider sends an HTTP POST to your URL when an event happens.
- **Examples:** Stripe → "payment succeeded". GitHub push → triggers CI/CD (Jenkins / GitHub Actions).
- **WebSocket vs Webhook:** A WebSocket is a live connection to a client. A webhook is a one-off callback between servers.

#### 26. Microservices
- **Monolith problem:** One codebase. One bug or a risky deploy can take down everything.
- **Microservices:** Small independent services with one job each, their **own database**, and independent scaling and deploys.
- **They talk via:** APIs (synchronous) or message queues (asynchronous).
- **AWS:** ECS/EKS, Lambda

#### 27. Message Queues
- **What:** A producer puts a message on a queue, and a consumer processes it later (**asynchronous**).
- **Example:** The checkout service drops an "order placed" message and the payment and email services pick it up.
- **Pros:** Decoupled services, absorbs traffic spikes, keeps messages safe if a consumer is down.
- **Tools:** Kafka, RabbitMQ. **AWS:** SQS (queue), SNS (pub/sub), Kinesis/MSK (streams)

#### 28. Rate Limiting
- **What:** Caps requests per client in a time window (e.g., 100 requests/min). Going over returns **HTTP 429 Too Many Requests**.
- **Algorithms:**
  - **Fixed Window:** Count per minute. Simple, but allows bursts at window edges.
  - **Sliding Window:** Smooths out those edge bursts.
  - **Token Bucket:** Tokens refill at a fixed rate and each request spends one. Allows controlled bursts.
- **AWS:** API Gateway throttling, WAF rate-based rules

#### 29. API Gateway
- **What:** The single front door for microservices. It handles **auth, rate limiting, logging, monitoring and routing**.
- **Flow:** Client → Gateway (validate) → the right service → response.
- **Tools:** NGINX, Kong. **AWS:** API Gateway

#### 30. Idempotency
- **What:** Sending the same request twice has the same effect as sending it once.
- **Why:** Retries, double-clicks and refreshes could otherwise charge a card twice.
- **How:** The client sends a unique **idempotency key**. The server checks whether it has seen that key: if so, it returns the stored result; if not, it processes the request and saves the key.
- **Note:** GET, PUT and DELETE are idempotent by design. POST is not, so it needs a key.

---

### Quick recall sheet
| Problem | Concept / tool |
|---|---|
| Can't remember IPs | DNS |
| Hide or protect servers | Reverse proxy |
| One server too small | Vertical, then horizontal scaling |
| Spread traffic | Load balancer |
| Slow queries | Index, cache, denormalize |
| Too many reads | Read replicas + cache |
| Too much data or too many writes | Sharding |
| Big files | Blob storage (S3) |
| Far-away users | CDN / multi-region |
| Real-time to client | WebSockets |
| Event notification between servers | Webhooks |
| Slow or fragile service calls | Message queue |
| Abuse or traffic spikes | Rate limiting (429) |
| Many services, one entry point | API gateway |
| Duplicate payments | Idempotency key |
| Consistency vs availability | CAP theorem |


---

## Part 2 — Extra details from the article's diagrams

The article's illustrations carry concrete examples that Part 1 only mentions. These are the ones worth remembering. (The article's cover image is the list of all 30 concepts, in the same order as Part 1.)

- **Client-server / HTTP (concept 6).** A request is a method plus path plus headers: `GET /index.html`, `Host: www.example.com`, `User-Agent: Mozilla`, `Cookie: sessionId=123`. A response is a status line plus headers plus body: `HTTP/1.1 200 OK`, `Content-Type: text/html`, `Content-Length: 142`.
- **APIs (concept 7).** Client sends a request to the API, the API talks to the API server, and the response comes back the same way. The API is the contract in the middle.
- **REST (concept 8).** Example: `GET /api/users/123` to the Users Service returns JSON `{ "id": 123, "firstName": "John", "secondName": "Smith", "email": "john.smith@example.com" }`.
- **SQL vs NoSQL (concept 11).** One relational table versus four NoSQL shapes: **key-value** (K1→V1), **column store**, **graph** (nodes and edges), **document** (a tree of nested records).
- **Sharding (concept 17).** A database with 3 million rows becomes 3 shards with 1 million rows each.
- **Vertical partitioning (concept 18).** One `Users` table (`user_id, name, email, last_login, billing_address, payment_method`) splits into three: `User_Profile (user_id, name, email)`, `User_Login (user_id, last_login)` and `User_Billing (user_id, billing_address, payment_method)`.
- **Caching, cache-aside (concept 19).** The application first reads from the cache (a *cache hit* ends here). On a *cache miss* it reads from the database, then writes the result to the cache. The cache in the diagram is Redis.
- **Denormalization (concept 20).** Two normalized tables, `Users (user_id, name, email, address)` and `Orders (order_id, user_id, product, amount)`, are merged into one `User_Orders` table (`order_id, user_id, user_name, user_email, product, amount`). Sample rows: order 101 Alice a@xyz.com iPhone 15 999.00; order 102 Alice AirPods Pro 249.00; order 103 Bob b@xyz.com Kindle 129.00. Alice's name and email now repeat on every order, which is the cost of skipping the join.
- **CDN (concept 23).** A world map: one **origin server** (in North America) and several **CDN servers** near users on every continent. Each user connects to the nearest CDN server; only a miss goes back to the origin.
- **Webhooks (concept 25).** A user pays a provider. The provider then sends `POST /api/webhooks/payment HTTP/1.1` to the receiver's registered webhook URL (`https://myapp.com/api/webhooks/payment`).
- **WebSockets (concept 24).** Four steps on one long-lived connection: initiating handshake, connection established, data transfer (both directions), connection closure.
- **Microservices (concept 26).** Order, Payment, Inventory and Shipping services, each with its **own database**, each drawn as several replicas.
- **Message queues (concept 27).** Producers 1-3 write into a **broker** that holds Queue 1 and Queue 2. Consumers 1-3 pull messages and send an **ACK** back so the broker knows the message was processed (and can redeliver if no ACK arrives).
- **API gateway (concept 29).** Clients all go through one gateway that does authentication, rate limiting, logging, monitoring and request routing, then forwards to the right microservice.

---

## Part 3 — System design interview handbook notes

Three groups of building blocks, then an interview template, 40 tips and 10 practice questions.

### 3.1 Fundamentals (20)

1. **Scalability.** The ability to handle a growing amount of load by adding resources. A system that can keep evolving to support more work is scalable.
2. **Availability.** The share of time a system is operational and reachable. `Availability = Uptime / (Uptime + Downtime)`.

   | Availability | Downtime per year | Called |
   |---|---|---|
   | 99% | 3.65 days | two nines |
   | 99.9% | 8.76 hours | three nines |
   | 99.99% | 52.56 minutes | four nines |
   | 99.999% | 5.26 minutes | five nines |
   | 99.9999% | 31.5 seconds | six nines |
3. **Latency vs throughput.** *Latency* is the time one request takes (low latency = responsive). *Throughput* is work done per unit time, usually requests per second (RPS) or transactions per second (TPS).
4. **CAP theorem.** A distributed data store cannot guarantee all three at once.
   - **Consistency:** every read gets the most recent write, or an error.
   - **Availability:** every request gets a non-error response, with no promise that it holds the latest write.
   - **Partition tolerance:** the system keeps working even when the network drops or delays messages between nodes.
5. **Load balancers.** Spread incoming traffic across servers so none is overwhelmed. Algorithms: **Round Robin** (circular order), **Weighted Round Robin** (by server capacity), **Least Connections** (fewest active connections), **Least Response Time** (fastest server), **IP Hash** (client IP decides the server).
6. **Databases.** An organized collection of data that can be accessed, managed and updated. Types: relational (RDBMS), NoSQL, in-memory, graph, time series, spatial.
7. **CDN.** A geographically distributed network of servers that delivers HTML, JS, CSS, images and video from the location nearest the user. This cuts the distance, so latency drops and load times improve. Requests are redirected to the nearest server.
8. **Message queues.** Let parts of a system exchange messages **asynchronously**. Producers send a message and move on. Several consumers can pull from the queue, which spreads the work.
9. **Rate limiting.** Protects services from being overwhelmed by one client. Algorithms: **Token Bucket** (allows bursts within an overall rate), **Leaky Bucket** (smooths traffic to a constant rate), **Fixed Window Counter** (limit per fixed interval), **Sliding Window Log** (tracks requests in a rolling window), **Sliding Window Counter** (smooths between adjacent fixed windows).
10. **Database indexes.** A lookup table of indexed column values plus pointers to rows. Without one the database scans every row; with one it jumps to the exact location.
11. **Caching.** Keeps copies of data in a fast layer to cut latency and offload the main store.
    - **Strategies:** *Read-Through* (cache fetches missing data from the source itself), *Write-Through* (write to cache and source together), *Write-Back* (write to cache first, update the source later), *Cache-Aside* (the application manages reads and cache population).
    - **Eviction policies:** *LRU* (least recently used), *LFU* (least frequently used), *FIFO* (oldest first), *TTL* (expire after a set time).
12. **Consistent hashing.** Spreads data across a cluster so that adding or removing a node moves only a small share of the data. Picture a ring from 0 to 2^n−1. Servers and data items are both hashed onto the ring, and an item lives on the first server found moving **clockwise** from its position.
13. **Database sharding.** Horizontal scaling that splits one large database into smaller independent **shards** on separate servers, each owning a subset of the data. Less load per server, faster queries.
14. **Consensus algorithms.** Make all nodes agree on the same state or sequence of events despite latency, crashes or asynchrony. **Paxos:** a leader proposes a value and a majority of nodes accepts it. **Raft:** one node is the leader, manages log replication and keeps the cluster consistent.
15. **Proxy servers.** Intermediaries between users and the internet. **Forward proxy** sits in front of the client. **Reverse proxy** sits in front of web servers.
16. **Heartbeats.** Periodic messages between components to monitor health. Without them, failure detection is slow, which means delayed recovery, more downtime and less reliability.
17. **Checksums.** A fingerprint attached to data before sending. The receiver recomputes it. A match means the data was not modified or damaged.
18. **Service discovery.** Lets services find each other dynamically without hard-coded network locations. Services register in a **service registry**, the single source of truth that others query.
19. **Bloom filters.** A probabilistic structure that answers "**definitely not** in the set" or "**possibly** in the set". Start with `m` bits set to 0 and `k` hash functions. To add an item, set the `k` bit positions to 1. To query, check the same positions: any 0 means definitely absent; all 1s means present or a false positive.
20. **Gossip protocol.** Decentralized spread of information, like word of mouth. A node holds some information; at regular intervals each node picks another at random and shares it; receivers merge what they hear; eventually every node converges on the same information.

### 3.2 Trade-offs (11)

| Pair | Option A | Option B |
|---|---|---|
| Vertical vs horizontal scaling | **Vertical:** a bigger machine (CPU, RAM, storage). Simple, but there is a physical limit and it is a single point of failure | **Horizontal:** more servers. Near-limitless scale, but you now manage a distributed system |
| Strong vs eventual consistency | **Strong:** once a write is acknowledged, every later read sees it | **Eventual:** given enough time all nodes converge, with no promise of when |
| Stateful vs stateless | **Stateful:** the server remembers the client between requests (sessions, transaction details) | **Stateless:** every request is independent and carries everything the server needs |
| Read-through vs write-through cache | **Read-through:** the cache sits between app and store; on a miss the cache loads, stores and returns the data | **Write-through:** every write goes to the cache and the database; it counts as done only when both succeed |
| SQL vs NoSQL | **SQL:** predefined schema; best for complex queries, ACID transactions (finance) and stable structure. MySQL, PostgreSQL, Oracle | **NoSQL:** flexible and scalable; best for big data, fast iteration, horizontal scale. MongoDB, Cassandra, Redis |
| REST vs RPC | **REST:** resource-based URLs, standard HTTP methods, stateless, JSON or XML | **RPC:** action-based, many protocols (HTTP, TCP), often custom methods and formats |
| Synchronous vs asynchronous | **Sync:** tasks run in order; easy to reason about (reading a file line by line) | **Async:** tasks run concurrently; better responsiveness for I/O-bound work (background jobs) |
| Batch vs stream processing | **Batch:** large volumes at scheduled times; high latency; ETL, reporting, backups | **Stream:** processed as it arrives in milliseconds to seconds; fraud detection, live feeds, IoT |
| Long polling vs WebSockets | **Long polling** : the client keeps asking the server for updates, so there is extra latency and load even when nothing is new. (In the classic form the server holds each request open until data exists.) | **WebSockets:** one persistent full-duplex connection; both sides send at any time without HTTP overhead |
| Normalization vs denormalization | **Normalization:** split data into related tables so each fact is stored once (less redundancy, better integrity). Example: customers and orders in separate tables | **Denormalization:** combine tables to speed queries, accepting duplicate data. Example: store the latest comments with each blog post |
| TCP vs UDP | **TCP:** reliable, ordered, connection-oriented, slower (web, file transfer) | **UDP:** fast, connectionless, no guarantees (video streaming, gaming) |

### 3.3 Architectural patterns (5)

1. **Client-server.** Clients (browser, mobile app, desktop app) send requests and show results. Servers process requests and manage resources such as databases.
2. **Microservices.** A set of loosely coupled, independently deployable services. Each handles one business function, talks over lightweight protocols (HTTP/REST or queues) and has **its own database**.
3. **Serverless.** The cloud provider runs the infrastructure and scaling. You deploy functions triggered by events and pay only for compute time used. Good for file processing, workflows and real-time streams.
4. **Event-driven (EDA).** Components react to events (state changes), communicate asynchronously and stay decoupled. Many consumers can process events in parallel.
5. **Peer-to-peer.** No central server. Every peer is both client and server, sharing resources directly. No single point of failure, and it scales as peers join.

### 3.4 The interview template: 7 steps

1. **Clarify requirements.**
   - *Functional:* core features; who the users are (customers, internal teams); how they interact (web, mobile, API); key data types (text, images, structured); external or third-party integrations.
   - *Non-functional:* read-heavy or write-heavy and the ratio; allowed downtime or high availability; latency targets; how critical consistency is; whether to rate limit.
2. **Capacity estimation** (check with the interviewer that it is wanted). Daily and monthly users and peak concurrency; reads and writes per second; storage; cache memory; network bandwidth.
3. **High-level design.** Draw the blocks: clients, application servers, load balancers, services, databases, storage (files, images, video), caching, message queues (if async), external services (such as payment gateways).
4. **Database design.**
   - *Data modeling:* entities (users, products, orders), relationships, attributes, primary keys, normalization for integrity.
   - *Choose storage:* relational for structured data with complex relationships and ACID; NoSQL for unstructured or semi-structured data, high scale and eventual consistency; combine both if the data differs.
5. **API design.** List the APIs to expose and pick a style (REST, GraphQL, RPC). Pick protocols: **HTTPS** for REST and web, **WebSockets** for real-time two-way (chat), **gRPC** for efficient service-to-service calls, **AMQP / MQTT** for async messaging with queues.
6. **Dive deep into key components.** Follow the interviewer. A URL shortener means the short-URL generation algorithm; a chat app means real-time send and receive. Common areas: databases (sharding, replicas), application servers (more servers behind the load balancer), caching (where to add it, how to invalidate).
7. **Address key concerns.**
   - *Scalability and performance:* scale up or out with load balancers, caching, indexes, denormalization where needed, partitioning and sharding, asynchronous processing.
   - *Reliability:* find single points of failure; add redundancy (multiple load balancers, replicas); geographic redundancy; replication for availability and durability; circuit breakers to stop cascading failures; retries with exponential backoff; monitoring and alerting.

### 3.5 The 40 interview tips

1. Understand functional and non-functional requirements before designing.
2. Define the use cases and constraints clearly.
3. There is no perfect solution. It is all trade-offs.
4. Assume everything can and will fail. Make it fault tolerant.
5. Keep it simple. Avoid over-engineering.
6. Design for scalability from the ground up.
7. Prefer horizontal over vertical scaling.
8. Use load balancers for availability and to distribute traffic.
9. Use SQL for structured data and ACID transactions.
10. Use NoSQL for unstructured data.
11. Use a graph database for highly connected data.
12. Shard to scale SQL databases horizontally.
13. Index to speed up read queries.
14. Assume everything can and will fail (it is tip 4 again).
15. Rate limit to prevent overload and DoS attacks.
16. Use WebSockets for real-time communication.
17. Use heartbeats to detect failures.
18. Use a message queue for asynchronous communication.
19. Partition and shard large datasets.
20. Denormalize for read-heavy workloads.
21. Use Bloom filters to check membership in a large dataset quickly.
22. Use CDNs to cut latency for a global user base.
23. Use caching to reduce database load and response time.
24. Use a **write-through** cache for write-heavy applications.
25. Use a **read-through** cache for read-heavy applications.
26. Use object storage such as S3 for large datasets and media.
27. Replicate data and add redundancy to avoid single points of failure.
28. Use autoscaling to absorb traffic spikes.
29. Use asynchronous processing for background tasks.
30. Use batch processing for non-urgent work.
31. Make operations **idempotent** to simplify retries and error handling.
32. Use a data lake or warehouse for analytics and reporting.
33. Log and monitor comprehensively.
34. Use circuit breakers so one failing service cannot take down the system.
35. Practise chaos engineering to find weaknesses.
36. Design for statelessness when possible.
37. Use failover to switch automatically to a redundant system.
38. Spread across several data centers to survive local failures.
39. Use TTLs to expire cached data and limit staleness.
40. Pre-populate critical data in the cache to avoid cold starts.

### 3.6 The 10 most common interview questions (requirements to state)

| # | System | Functional requirements | Non-functional requirements |
|---|---|---|---|
| 1 | **URL shortener (TinyURL)** | Unique short URL for a long URL; redirect to the original; custom short URLs (optional); link expiration; usage analytics (optional) | 99.9% availability; redirects in milliseconds; millions of requests per day; durable for years; security against phishing |
| 2 | **Chat app (WhatsApp)** | One-on-one and group chats; online/offline status; delivery status (sent, delivered, read); media messages (images, video, voice notes, documents); push notifications (optional) | Real-time delivery with minimal latency; millions of concurrent users; highly available (may trade availability for consistency); durable, so no lost messages |
| 3 | **Social media (Instagram)** | Upload images and videos; like, comment, share; follow and unfollow; news feed from followed users; tagging in posts and comments | 99.9% availability; low-latency feed generation; millions of concurrent users; durable uploads; **eventual consistency** is fine (a photo can appear late) |
| 4 | **Video streaming (YouTube)** | Upload videos with titles, descriptions, tags, thumbnails; on-demand streaming; search videos, channels, playlists; like, dislike, comment, share; view counts | 99.99% availability; real-time streaming without lag; horizontal scaling; durable uploads |
| 5 | **E-commerce (Amazon)** | Sellers list products (title, description, price, images, specs); cart and wishlist; search by keyword, category, brand; place orders; ratings and reviews | Millions of users, products and transactions; 99.9% availability; low latency for page load, search and checkout; durable critical data |
| 6 | **Ride sharing (Uber)** | See nearby drivers| Millions of users and rides; low latency for matching, GPS and requests; 99.9% availability; riders and drivers see a consistent view |
| 7 | **File storage (Google Drive)** | Upload files of any type and size; download; share by link or email; search by name, type, content, metadata; sync across devices | Millions of users and billions of files; low-latency upload, download and search; high availability; consistent sync across devices; durable |
| 8 | **Web crawler** | Fetch URLs efficiently; handle text, images, multimedia; prioritize URLs (importance, freshness); store crawled data in a database or file system | Scale to millions or billions of pages; low latency in fetching and processing; high throughput (pages per unit time) |
| 9 | **Notification system** | Email, SMS, push (mobile and web) and in-app channels; transactional, promotional and informational types; scheduled delivery; bulk sending for campaigns; automatic retries | Millions per minute at peak; 99.99% availability; low latency for real-time and high-priority messages; reliable delivery on every channel |
| 10 | **Logging and monitoring** | Collect logs from apps, servers, databases, microservices; support JSON, plaintext, XML; archive old logs to cold storage; query by time, level, source; alerts on patterns, thresholds, anomalies | Scale horizontally with volume; low-latency ingestion for real-time monitoring; 99.99% availability; durable with replication across nodes or data centers |

---

## Part 4 — "System Design Interview Questions and Answers (50)" (from your screenshots)

The guide has **20 beginner, 20 intermediate and 10 difficult** questions with Mermaid architecture diagrams. Your four screenshots capture only part of the beginner section. What they show:

**Q1. What is system design?** The process of defining architecture, components, data flow and trade-offs to build scalable, reliable software. Key goals: meet functional requirements (what the system does); meet non-functional requirements (scale, latency, reliability, security); balance trade-offs (cost vs performance, consistency vs availability).

**Q2. Horizontal vs vertical scaling?** *Vertical (scale up):* add more CPU/RAM to one server. *Horizontal (scale out):* add more servers and distribute traffic. Horizontal is usually preferred for internet-scale systems because it avoids single-machine limits.

**Q4 (diagram only, title not captured).** User → Application → Cache. On a **hit** the cache returns the data to the application. On a **miss** the application goes to the Database.

**Q5. What is a CDN?** A globally distributed set of edge servers that serve static content closer to users. Benefits: lower latency, reduced origin-server load, better global performance.

**Q6. What is database indexing?** A data structure (often a B-tree) that speeds up queries by avoiding full table scans. Trade-off: faster reads, but slightly slower writes and more storage.

**Q7. SQL vs NoSQL: when to use each?** *SQL:* strong schema, joins, ACID transactions, relational data. *NoSQL:* flexible schema, high write throughput, horizontal scaling, denormalized data. Choose based on access patterns, consistency needs and scale.

**Q8. What is replication in databases?** Copies data from a primary database to one or more replicas. Benefits: read scaling (serve reads from replicas), high availability, disaster recovery.

**Q9. What is sharding?** Splits data across multiple database nodes using a **shard key**. Benefits: higher read and write throughput, better storage scalability. Challenge: cross-shard queries and rebalancing complexity. Diagram: Application → Shard Router → Shard 1, 2, 3.

**Q10. What is CAP theorem?** In a distributed system under a network partition you can guarantee at most two of the three properties. (The screenshot ends before the list; see Part 3.1 item 4.)

**Q14 (title not captured; options visible).** Load-balancing algorithms: round robin, least connections, IP hash, weighted routing. "Choice depends on traffic pattern and server heterogeneity."

**Q15. What is the role of an API gateway?** An entry point for clients to backend services. It handles authentication and authorization, rate limiting, routing, and request and response transformation.

**Q16. What is a message queue?** Decouples producers and consumers via asynchronous communication. Benefits: smoother traffic spikes, better fault isolation, retry and dead-letter mechanisms. Diagram: Producer → Message Queue → Consumer 1 and Consumer 2.

**Not captured by the screenshots:** Q3, Q11-Q13 and Q17-Q50, plus the start of Q4 and the options of Q10.

---

## Part 5 — Low-level design (LLD) and design-pattern guide (9 pages)


### 5.1 Why design patterns, and the design flow

Patterns are proven solutions to common design problems. They improve reusability, maintainability and scalability, reduce complexity, and help you think like a senior engineer. They are **not copy-paste code**; they are about solving problems in the best possible way. Flow: **1 Requirements → 2 Identify entities → 3 Define relationships → 4 Apply patterns → 5 Design the solution.**

Pattern families (Gang of Four): **Creational** (how objects are created), **Structural** (how classes and objects are composed), **Behavioral** (how objects communicate).

### 5.2 The top 10 LLD design patterns

| Pattern | Problem it solves | Idea | Use cases |
|---|---|---|---|
| **Singleton** | Ensure a class has only one instance with a global access point | Private constructor plus a static `getInstance()` | Logger, config manager, cache, DB connection pool |
| **Factory** | Create objects without exposing the creation logic | A factory class or method `create(type)` returns Product A, B or C | Notification system, payment gateway, vehicle factory, UI components |
| **Strategy** | Define a family of interchangeable algorithms | A `Strategy` interface with concrete strategies; a `Context` holds one and calls `execute()` | Payment methods, sorting algorithms, pricing engine, discount calculation |
| **Observer** | One-to-many dependency: when one object changes, all dependents are notified | A `Subject` with `attach / detach / notify`; observers implement `update()` | Notification service, event bus, stock price updates, chat apps |
| **Builder** | Construct a complex object step by step | A `Director` drives a `Builder` (`buildPartA`, `buildPartB`, `getResult`) to produce the Product | User builder, SQL query builder, HTTP request builder, document generator |
| **Decorator** | Add behavior to an object dynamically without changing its structure | Wrap the object in decorators that add responsibilities | Coffee machine, pizza toppings, logging, compression, encryption |
| **Adapter** | Make incompatible interfaces work together | An adapter converts one interface into the one the client expects | Third-party APIs, payment providers, legacy systems, database migration |
| **Command** | Encapsulate a request as an object | The invoker executes command objects; each command calls a receiver | Undo/redo, task scheduler, queue processing, remote controls |
| **State** | Let an object change behavior when its internal state changes | State classes handle behavior per state; the context delegates | ATM machine, elevator, vending machine |
| **Chain of Responsibility** | Avoid coupling the sender of a request to its receiver | Pass the request along a chain of handlers until one handles it | Authentication, logging, approval workflow |

**Pattern selection guide.** Need only one instance → Singleton. Create objects based on type → Factory. Multiple algorithms for the same work → Strategy. One-to-many notifications → Observer. Complex object creation → Builder. Add responsibilities dynamically → Decorator. Incompatible interfaces → Adapter. Request as an object → Command. Behavior changes with state → State. Pass a request along a chain → Chain of Responsibility.

**Best practices.** Prefer composition over inheritance. Program to interfaces, not implementations. Keep classes small and focused. Follow SOLID. Choose the right pattern, not any pattern. Do not overuse patterns. Understand the problem before the pattern. Document pattern usage with examples. *Patterns are tools, not rules.*

### 5.3 The LLD design process (10 steps)

1. **Requirement gathering:** understand the problem and the functional and non-functional requirements.
2. **Identify entities and responsibilities:** nouns become entities; decide what each is responsible for.
3. **Identify relationships:** associations (uses, has-a, belongs-to).
4. **Design classes and interfaces:** attributes, methods and interfaces.
5. **Define interactions:** low-level flow of how objects cooperate.
6. **Handle edge cases and validations:** error scenarios and constraints.
7. **Draw UML diagrams:** class, sequence, activity, and state if needed.
8. **Review and refactor:** remove duplication, simplify.
9. **Implementation:** translate to clean, maintainable, extensible code.
10. **Testing:** unit tests and different scenarios.

**Key principles:** simple; loose coupling (objects independent, minimal dependencies); high cohesion (each class has one responsibility); encapsulation (hide details, expose only what is needed); abstraction (focus on essentials); reusability; extensibility.

**Choosing objects.** Look for **nouns** in the problem statement. Example, "Design a Parking Lot System": ParkingLot, Vehicle, ParkingSpot, Ticket, Payment, Entrance, Exit. Do not blindly create classes: think about responsibility, one class = one responsibility (SRP), avoid "god" classes, prefer composition over inheritance, program to interfaces.

**Relationship types:** Association (uses), Aggregation (has-a, weak), Composition (strong has-a), Inheritance (is-a), Dependency (depends on).

**Multiplicities:** `1` exactly one; `0..1` zero or one; `*` zero or more; `1..*` one or more; `m..n` between m and n; `n` exactly n. Example: `ParkingLot 1 — has — * ParkingSpot`.

### 5.4 HLD vs LLD

| | High-Level Design | Low-Level Design |
|---|---|---|
| Goal | Overall system design and architecture | Detailed design of individual components and classes |
| Focus | System components and their relationships | Classes, methods, attributes and their interactions |
| Level | System-level (macro) | Module-level (micro) |
| Created by | Solution architect | Developers / designers |
| Contains | Modules, components, data flow, technologies | Classes, objects, methods, interfaces, relationships |
| Diagrams | Architecture, component, deployment | Class, sequence, activity, state |
| Example | The architecture of BookMyShow | The Booking, Payment and Seat Management modules |

**HLD answers "what"; LLD answers "how".** Ride-booking app example: HLD = User, Driver, Payment and Notification services, DB, APIs. LLD = User, Driver, Booking and Payment classes with methods, attributes and relations.

**LLD interview tips:** understand the requirements; identify entities, attributes and responsibilities; choose the right objects and classes; apply SOLID; use design patterns where required; draw diagrams; handle edge cases; keep the design extensible and maintainable; communicate your thought process; review and refine. *Good design is simple, flexible and easy to extend.*

### 5.5 UML and the 10 diagram types

UML (Unified Modeling Language) is a standard visual language for modeling software: a common way to visualize systems, better team communication, and a blueprint for developers. You do not need every diagram every time; use the ones that add the most value.

| # | Diagram | Shows | Use for |
|---|---|---|---|
| 1 | **Class** | Classes, attributes, methods, relationships | Structure of classes and relationships |
| 2 | **Sequence** | Object interactions in time order | How objects interact over time |
| 3 | **Activity** | Flow of activities or business processes | Workflows and business processes |
| 4 | **State** | States of an object and transitions | State transitions of objects |
| 5 | **Use case** | System functionality from the user's view | Requirements and system scope |
| 6 | **Component** | System components and dependencies | Components and their dependencies |
| 7 | **Deployment** | Physical deployment of artifacts on hardware nodes | Deployment architecture |
| 8 | **Package** | How packages are organized and depend on each other | Organizing model elements |
| 9 | **Communication** | Object interactions and the links between them | Alternative to a sequence diagram (focus on links) |
| 10 | **Object** | Instances of classes at a point in time | A snapshot of objects and their values |

**Visibility notation:** `+` public (everywhere), `-` private (within the class), `#` protected (class and subclasses), `~` package (within the package). **Class notation:** a box with the class name, attributes (`- attribute: Type`) and methods (`+ method(): Type`).

### 5.6 OOP concepts (the foundation of LLD)

OOP is a paradigm built on **objects** that contain data (attributes) and code (methods). Benefits: modularity, reusability, maintainability, scalability, flexibility, real-world modeling.

| Pillar | Meaning | Example |
|---|---|---|
| **Encapsulation** | Bundle data and the methods that operate on it into one unit and restrict direct access | `Account` with private `balance` and `pin`, public `deposit()` / `withdraw()` |
| **Abstraction** | Hide unnecessary detail and show only essentials | `Shape` with `draw()`, implemented by `Circle` and `Rectangle` |
| **Inheritance** | A child class inherits properties and behavior from a parent | `Car` is a `Vehicle` (`start`, `stop`, plus `drive`) |
| **Polymorphism** | One interface, many forms | `Payment.pay()` implemented by `UPIPayment`, `CardPayment`, `WalletPayment` |

**Class vs object:** a class is the blueprint; an object is an instance. Example: class `Student (name, rollNo, study())` creates objects `s1` (Abhi, 101) and `s2` (Rohit, 102).

**Access modifiers**

| Modifier | Same class | Same package | Subclass (other package) | Other package |
|---|---|---|---|---|
| public | yes | yes | yes | yes |
| protected | yes | yes | yes | no |
| default (package-private) | yes | yes | no | no |
| private | yes | no | no | no |

**Best practices:** follow SOLID; keep classes small and focused; prefer composition over inheritance; program to interfaces; write clean, readable, maintainable code. *Treat objects as real-world entities. Focus on what they do, not how they do it. OOP is a tool, not a rule.*

**When to use OOP in LLD:** many related entities; a system expected to grow and change; need for reusability and extensibility; modeling real-world scenarios.

### 5.7 SOLID principles

| Principle | Rule | Example |
|---|---|---|
| **S** Single Responsibility | A class has one reason to change | `Invoice` calculates the total; `InvoicePrinter` prints it |
| **O** Open/Closed | Open for extension, closed for modification | A `Shape` interface lets you add new shapes without changing existing code |
| **L** Liskov Substitution | Subclass objects can replace superclass objects without breaking the app | `Penguin` is not a `Bird` that can `fly()`, so it should not inherit a `fly()` it cannot do |
| **I** Interface Segregation | Do not force a class to implement interfaces it does not use | Split a fat `Worker` (work, eat, sleep) so `Robot` implements only `work` |
| **D** Dependency Inversion | High-level modules should not depend on low-level ones; both depend on abstractions | `OrderService` depends on a `PaymentGateway` interface, not on Razorpay or PayPal directly |

Why SOLID matters: less coupling between classes, better readability, better reusability and testability, easier change and extension.

**Common OOP vocabulary:** Class (blueprint, `class Car {}`); Object (instance, `Car c1 = new Car();`); Attribute (property, `String name;`); Method (behavior, `void start();`); Constructor (initializer, `Car() {}`); Encapsulation (`private String name;`); Abstraction (`interface Shape {}`); Inheritance (`class Bike extends Vehicle {}`); Polymorphism (`Shape s = new Circle(); s.draw();`).

---

## Part 6 — Study index

### 6.1 Finding things

- **Concepts:** Foundations, Networking, Databases, Caching, Messaging, Microservices, Cloud, Design Patterns, Security, Monitoring.
- **17 LLD systems:** Parking Lot, Library Management, Hotel Management, Cab Booking, Food Delivery, Movie Ticket Booking, ATM Machine, Elevator, Chess, Snake Game, Splitwise, BookMyShow, Amazon Shopping Cart, WhatsApp, Instagram, Netflix, Uber.
- **12 HLD systems:** TinyURL, YouTube, Netflix, WhatsApp, Instagram, Twitter/X, Uber, Google Drive / Dropbox, Zoom, Notification Service, Distributed Rate Limiter, Web Crawler.
- **Interview prep:** 100 FAANG-style questions, 20 incident scenarios, 20 MCQs, mistakes to avoid, the 6-step framework (Clarify → Estimate → High-level design → Deep dive → Failure and trade-offs → Wrap-up).
- **Deep dives (218-244):** Raft and Paxos, distributed transactions (2PC/3PC), logical and vector clocks, gossip, write-ahead logs, B-trees vs LSM-trees, storage engines, query planning, Kafka internals, consumer-group rebalancing, stream processing, exactly-once, Redis internals and cluster, cache coherence, L4 vs L7 load balancing, gateway patterns, bulkhead and backpressure, strangler fig migration, Kubernetes (pods, networking, operators, multi-cluster and GitOps), AWS Well-Architected, multi-region DR, serverless event-driven architecture, cost optimization.

### 6.2 "System Design Basics" (from the campus-placement guide in the same PDF, p. 1314)

- **Scalability.** Vertical: add resources to one server (easy; hardware limit and single point of failure). Horizontal: add servers (near-unlimited and redundant; more complexity and data-consistency issues). Example architecture: Load Balancer → Server 1, 2, 3 → Database (replicated) → Cache (Redis/Memcached).
- **Load balancing.** Distributes traffic. Algorithms: Round Robin (equal), Weighted Round Robin (by capacity), Least Connections (least loaded), IP Hash (same client, same server). Types: Layer 4 (transport: TCP/UDP) and Layer 7 (application: HTTP, content rules).
- **Caching.** Stores frequently used data. Types: client-side (browser cache, local storage), server-side (Redis, Memcached), CDN cache (distributed edge servers). Invalidation: TTL (auto-expire), LRU (remove unused), explicit invalidation (manual clearing).
- **Database sharding.** Strategies: range-based (e.g. user ID ranges), hash-based (a hash function), directory-based (a lookup table). Example: users 1-1000 → DB1, 1001-2000 → DB2, 2001-3000 → DB3.
- **CDN.** Serves content from the closest server: less latency, less server load, global availability.
- **Microservices.** Break a monolith into small independent services. Benefits: independent scaling, technology flexibility, fault isolation. Challenges: distributed-system complexity, data consistency, network latency.
- **Takeaways.** Horizontal scaling for large systems; load balancing distributes traffic; caching improves performance; sharding handles scale; a CDN reduces global latency; microservices give flexibility at the cost of complexity.

---

## Part 7 — One-page recall: where each idea lives

| If the question is about... | Start with |
|---|---|
| Reaching a server (DNS, HTTP/HTTPS, proxies, latency) | Part 1 items 1-6|
| API style (REST, GraphQL, gRPC, RPC) | Part 1 items 7-9; Part 3.2|
| Database choice, indexing, replication, sharding, denormalization | Part 1 items 10-20; Part 3.1 items 6, 10, 13|
| Scaling and load balancing | Part 1 items 12-14; Part 3.1 items 1, 5|
| Caching, eviction, consistent hashing, Bloom filters | Part 1 item 19; Part 3.1 items 11, 12, 19|
| Consistency, CAP, consensus | Part 1 item 21; Part 3.1 items 4, 14|
| Async messaging, webhooks, WebSockets, event-driven | Part 1 items 24-27; Part 3.2|
| Protecting a system (rate limiting, gateway, idempotency, circuit breakers) | Part 1 items 28-30; Part 3.4 step 7|
| How to run the interview | Part 3.4 (7 steps), 3.5 (40 tips), Part 6 framework|
| Practice systems | Part 3.6 (10 questions)|
| Object-oriented / low-level design | Part 5|

---

# Part 5 — System design notes, part 1

Networking, APIs, edge infrastructure, security basics, resilience, databases and caching.

## Networking and protocols

- **OSI / TCP-IP layers**: application (HTTP, DNS), transport (TCP, UDP), network (IP), link.
- **TCP**: connection-based, reliable, ordered (three-way handshake). **UDP**: connectionless, fast, no delivery guarantee.
- **HTTP/1.1** (one request at a time per connection), **HTTP/2** (multiplexing many requests over one connection, header compression), **HTTP/3** (runs over QUIC on UDP, faster connection setup, no head-of-line blocking at the transport layer).
- **TLS handshake**: agree on keys and verify the server certificate before encrypted traffic flows.

## API styles

| Style | Strengths | Weaknesses |
| --- | --- | --- |
| REST | Simple, cacheable, widely understood | Over/under-fetching, many round trips |
| GraphQL | Client asks for exactly the fields it needs | Caching and query-cost control are harder |
| gRPC | Fast binary (Protocol Buffers), streaming, strict contracts | Less browser-friendly, harder to inspect |
| WebSockets | Two-way, real-time | Stateful connections to scale |
| Webhooks | Server pushes events to a client URL | Receiver must be reachable and verify signatures |

Good API habits: versioning (`/v1/`), pagination (cursor-based for large lists), idempotency keys for POSTs that create payments/orders, consistent error format.

## DNS, CDN and proxies

- **DNS** resolves names to IPs: browser cache → OS → recursive resolver → root → TLD → authoritative server. Record types: A/AAAA (IP), CNAME (alias), MX (mail), TXT. TTL controls caching.
- **CDN**: edge servers cache content close to users; pull CDN (fetch on first request) vs push CDN (you upload in advance).
- **Forward proxy** acts for clients (corporate filtering); **reverse proxy** sits in front of servers (TLS termination, caching, routing, e.g. Nginx).

## Load balancers and API gateways

- **L4 load balancer**: routes by IP/port — fast, protocol-agnostic. **L7**: understands HTTP — can route by path, header, cookie.
- Algorithms: round robin, weighted, least connections, IP hash, consistent hashing.
- **API gateway**: single entry point for clients — routing, authentication, rate limiting, request aggregation, protocol translation.

## Security basics

- **Cookies** hold session ids (`HttpOnly`, `Secure`, `SameSite`).
- **Sessions** store state on the server; **JWT** is a signed, self-contained token.
- **OAuth 2.0**: lets a user grant an app limited access to their data on another service without sharing their password (authorisation). Flows: authorization code with PKCE (web/mobile), client credentials (service-to-service).
- **OpenID Connect (OIDC)**: an identity layer on top of OAuth 2.0 — adds an ID token that says who the user is (authentication, "Sign in with …").

## Resilience patterns

| Pattern | Problem it solves |
| --- | --- |
| Rate limiting | Protects services from overload and abuse |
| Timeouts | Stops a slow dependency from holding threads forever |
| Retries with exponential backoff + jitter | Recovers from brief failures without stampedes |
| Idempotency | Makes retries safe (same request → same effect once) |
| Circuit breaker | Stops calling a failing dependency; fails fast, tries again later (closed → open → half-open) |
| Bulkhead | Isolates resources (thread pools) so one failure doesn't sink everything |
| Fallback | Return cached or default data when a dependency is down |

## Databases

### SQL vs NoSQL

| Type | Examples | Good for |
| --- | --- | --- |
| Relational | PostgreSQL, MySQL | Transactions, joins, structured data |
| Key-value | Redis, DynamoDB | Fast lookups by key, sessions, caching |
| Document | MongoDB | Flexible JSON-like records |
| Wide-column | Cassandra, HBase | Massive write throughput, time-series |
| Graph | Neo4j | Relationships (social networks, recommendations) |
| Search | Elasticsearch, OpenSearch | Full-text search, log analytics |
| Time-series | InfluxDB, TimescaleDB | Metrics over time |
| Vector | pgvector, Pinecone, Chroma, Weaviate | Similarity search over embeddings (semantic search, RAG) |

### ACID vs BASE
- **ACID**: Atomicity, Consistency, Isolation, Durability — traditional transactions.
- **BASE**: Basically Available, Soft state, Eventually consistent — many distributed NoSQL stores.

### Normalisation
Split data to remove duplication (1NF: atomic values; 2NF: no partial dependency on a composite key; 3NF: no dependency between non-key columns). Denormalise deliberately for read speed.

### Indexes
B-tree (equality + ranges, the default), hash (equality only), composite (column order matters — leftmost prefix rule), covering (all needed columns in the index), full-text, geospatial. Indexes speed reads but slow writes and use storage.

### Transactions and isolation
| Level | Prevents |
| --- | --- |
| Read uncommitted | Nothing much |
| Read committed | Dirty reads |
| Repeatable read | + non-repeatable reads |
| Serializable | + phantom reads (behaves as if transactions ran one at a time) |

- **Pessimistic locking**: lock rows before changing (`SELECT … FOR UPDATE`). **Optimistic locking**: check a version number at write time, retry on conflict.
- **MVCC**: readers see a snapshot while writers create new versions, so reads don't block writes (PostgreSQL, MySQL InnoDB).

### Replication, partitioning, sharding
- Leader–follower (one writer), multi-leader (writes in several regions, conflict resolution needed), leaderless (quorum reads/writes, e.g. Cassandra: `R + W > N`).
- Synchronous replication = no data loss, slower writes; asynchronous = faster, possible lag.
- **Partitioning** splits a table (often within one database); **sharding** spreads partitions across servers. Choose keys to avoid hot spots; resharding is painful, so consistent hashing helps.

## Caching

- Where: browser, CDN, API gateway, application (in-process), distributed cache (Redis), database buffer cache.
- Strategies: cache-aside, read-through, write-through, write-behind, write-around.
- Eviction: LRU, LFU, TTL.
- Failure modes:
  - **Cache stampede / thundering herd**: many requests miss at once — use locks or request coalescing, staggered TTLs.
  - **Cache penetration**: requests for non-existent keys — cache negatives or use a Bloom filter.
  - **Cache avalanche**: many keys expire together or the cache goes down — random TTL jitter, replicas.
  - **Stale data**: invalidate on write, or accept short TTLs.

## Bloom filters and consistent hashing

- **Bloom filter**: a bit array plus several hash functions. "No" is certain; "yes" may be a false positive. Uses: skip disk reads for missing keys, check if a username might be taken.
- **Consistent hashing**: keys and servers on a ring; each key goes to the next server clockwise. Adding a server moves only a small share of keys. Virtual nodes balance load.

---

# Part 6 — System design notes, part 2

Messaging, data patterns, microservices infrastructure, cloud, observability and advanced distributed-systems internals.

## Messaging

| System | Model | Typical use |
| --- | --- | --- |
| Kafka | Distributed append-only log; consumers track their own offsets; messages kept for a retention period | Event streaming, high throughput, replaying history |
| RabbitMQ | Broker with exchanges routing to queues; messages removed when acknowledged | Task queues, flexible routing |
| Amazon SQS | Managed queue (standard: at-least-once; FIFO: ordered, exactly-once processing within limits) | Decoupling AWS services |
| Google Pub/Sub, Amazon SNS | Managed publish/subscribe | Fan-out notifications |
| Pulsar | Log + queue, separate storage layer | Multi-tenant streaming |

### Delivery semantics
- **At-most-once**: may lose messages, never duplicates.
- **At-least-once**: never loses, may duplicate → make consumers **idempotent**.
- **Exactly-once**: hard; achieved within systems like Kafka with transactions, or effectively via idempotent processing.

### Other messaging ideas
- **Dead-letter queue (DLQ)**: messages that keep failing go aside for inspection instead of blocking the queue.
- **Ordering**: usually guaranteed only within a partition/key — send all events for one order with the same key.
- **Backpressure**: slow consumers signal producers to slow down, or the queue buffers.

## Data patterns for distributed systems

- **Event sourcing**: store every change as an event; current state is rebuilt by replaying events. Full audit trail; more complex queries.
- **CQRS**: separate models for writes (commands) and reads (queries), each optimised independently; often paired with event sourcing.
- **Saga**: a long business transaction across services as a series of local transactions, each with a **compensating action** to undo it (e.g. refund if shipping fails). Coordinated by choreography (events) or orchestration (a coordinator).
- **Transactional outbox**: write the business change and an "event to publish" row in the same database transaction; a relay publishes the outbox rows. Avoids "saved to DB but message lost".
- **Change data capture (CDC)**: stream database changes (from the transaction log) to other systems.

## Microservices infrastructure

| Concern | Solution |
| --- | --- |
| Finding services | Service discovery (registry + health checks; DNS-based in Kubernetes) |
| Following a request across services | Distributed tracing (trace id passed along every call) |
| Logs from many services | Centralised logging (structured JSON logs, correlation ids) |
| Service-to-service security, retries, traffic splitting | Service mesh (sidecar proxies such as Envoy; Istio, Linkerd) |
| Configuration and secrets | Central config service, secrets manager, environment variables |
| Turning features on/off without deploys | Feature flags |

### Deployment strategies
- **Rolling**: replace instances gradually.
- **Blue–green**: run the new version beside the old, switch traffic at once, switch back if needed.
- **Canary**: send a small percentage of traffic to the new version, watch metrics, expand.
- **Shadow**: copy live traffic to the new version without returning its responses.

## Cloud and containers

- Compute: VMs (EC2), containers (ECS, Kubernetes/EKS/GKE/AKS), serverless functions (Lambda, Cloud Functions, Azure Functions).
- Storage: object (S3, GCS, Blob), block (EBS), file (EFS); managed databases (RDS, DynamoDB, Cloud SQL, Cosmos DB).
- **Docker** packages an app and its dependencies into an image; **Kubernetes** schedules containers across machines, restarts failed ones, scales them (Horizontal Pod Autoscaler) and provides service networking.
- **Autoscaling** on CPU, memory, queue length or custom metrics; scale-in carefully to avoid dropping in-flight work.

## Architecture styles

- **MVC**: model (data), view (UI), controller (input handling).
- **MVVM**: view model exposes state the view binds to (common in front-end/mobile).
- **Layered**: presentation → business → data.
- **Clean / hexagonal (ports and adapters)**: business logic in the centre, independent of frameworks and databases; adapters connect it to the outside. Easy to test and to swap infrastructure.

## Security attacks to know

XSS, CSRF, SQL injection, **SSRF** (server tricked into fetching internal URLs such as cloud metadata endpoints), clickjacking (hidden frames trick clicks), DDoS (absorbed with CDNs, rate limiting, autoscaling), credential stuffing (reused passwords — use MFA and rate limits). The OWASP Top 10 is the standard checklist.

## Observability

- **Three pillars**: metrics (numbers over time), logs (events), traces (the path of one request).
- Tools: **Prometheus** (collects metrics), **Grafana** (dashboards), **ELK/OpenSearch** (log search), **OpenTelemetry** (vendor-neutral standard for emitting traces, metrics, logs), Jaeger/Zipkin (trace viewers).
- **SLI** = a measured indicator (e.g. % of requests under 300 ms). **SLO** = the target for it (99.9 %). **SLA** = a contract with consequences if missed. The **error budget** is the allowed failure (0.1 %) — spend it on releasing faster, stop releasing when it's gone.
- Golden signals: latency, traffic, errors, saturation.

## Advanced distributed-systems internals

### Consensus
- **Raft**: a leader is elected by majority vote; the leader replicates a log; an entry is committed once a majority stores it. Used by etcd, Consul.
- **Paxos**: the earlier, harder-to-understand family of consensus algorithms.
- Majorities mean a cluster of 5 tolerates 2 failures.

### Distributed transactions
- **Two-phase commit (2PC)**: coordinator asks everyone to *prepare*, then tells everyone to *commit*. Blocks if the coordinator dies at the wrong time.
- **Three-phase commit (3PC)**: adds a step to reduce blocking, rarely used in practice.
- Microservices usually prefer sagas over 2PC.

### Time and ordering
Physical clocks drift, so systems use **logical clocks**: **Lamport clocks** give an order consistent with cause and effect; **vector clocks** can also detect concurrent (conflicting) updates.

### Storage engines
- **Write-ahead log (WAL)**: write the change to an append-only log before applying it, so a crash can be recovered.
- **B-tree**: updates pages in place; great for reads and range scans (most relational databases).
- **LSM-tree**: buffer writes in memory, flush sorted files, merge them in the background (compaction); great for heavy writes (Cassandra, RocksDB). Reads may check several files — Bloom filters help.

### Kafka internals
Topics split into **partitions**; each partition is an ordered log replicated to several brokers with one leader. Consumers in a **consumer group** share partitions (one partition → one consumer in the group). The in-sync replica set decides when a write is safe.

### Stream processing
Tools: Kafka Streams, Flink, Spark Structured Streaming. Concepts: event time vs processing time, **windows** (tumbling, sliding, session), **watermarks** for late data, stateful operators with checkpoints.

### Redis internals
In-memory, mostly single-threaded command execution (simple and fast), data structures (strings, hashes, lists, sets, sorted sets, streams), persistence via snapshots (RDB) and/or append-only file (AOF), replication and Redis Cluster (hash slots) for scaling.

### Migration and reliability patterns
- **Strangler fig**: replace a legacy system piece by piece behind a routing layer until the old system can be removed.
- **Bulkhead** and **backpressure** keep failures and overload contained.
- **Multi-region disaster recovery**: backup/restore (cheapest, slowest), pilot light, warm standby, active–active (fastest, most expensive). Define **RPO** (how much data loss is acceptable) and **RTO** (how long recovery may take).

### Kubernetes extras
Pod networking (every pod has an IP), Services and Ingress for traffic, **operators** (controllers that automate running complex apps like databases), **GitOps** (Git is the source of truth; a tool like Argo CD syncs the cluster to it).

### Cloud best-practice frameworks
**Well-Architected** frameworks group concerns into pillars: operational excellence, security, reliability, performance efficiency, cost optimisation and sustainability.

### Serverless
Pay per execution, automatic scaling, no servers to manage. Watch out for cold starts, execution time limits, vendor lock-in and harder local testing.

---

# Part 7 — Low-level design and design patterns

## HLD vs LLD

| High-level design (HLD) | Low-level design (LLD) |
| --- | --- |
| Services, databases, caches, queues, how they connect | Classes, interfaces, methods, relationships inside one service |
| Scale, availability, data flow | Clean code structure, extensibility, correctness |
| Example: "a URL shortener with a load balancer, app servers, a key-value store" | Example: "`ShortUrlService`, `KeyGenerator` interface, `UrlRepository`" |

## An LLD interview process

1. **Clarify requirements** — functional (what it must do) and constraints (scale, concurrency, extensibility).
2. **Identify entities** — nouns in the requirements become candidate classes (parking lot: `ParkingLot`, `Level`, `Spot`, `Vehicle`, `Ticket`).
3. **Define relationships and responsibilities** — who owns whom, which class does what.
4. **Design classes and interfaces** — fields, key methods, where an interface allows future change.
5. **Apply patterns where they help** — not for decoration.
6. **Walk through use cases** — e.g. "car enters, gets a ticket, leaves, pays".
7. **Discuss testing and edge cases** — full lot, lost ticket, concurrent entry.

## OOP pillars recap

Encapsulation (hide state), abstraction (expose what, not how), inheritance (reuse), polymorphism (one interface, many forms). Prefer **composition over inheritance**: a `Car` *has an* `Engine` rather than *is a* subclass of it — easier to change.

## SOLID in practice

- **Single responsibility**: `InvoiceCalculator` computes; `InvoicePrinter` prints.
- **Open/closed**: add a `UpiPayment` class implementing `Payment` instead of editing a big `if/else`.
- **Liskov**: a `Square` that breaks `Rectangle`'s `setWidth` behaviour violates it.
- **Interface segregation**: split a fat `Machine` interface into `Printer`, `Scanner`.
- **Dependency inversion**: services depend on a `NotificationSender` interface, not on `SmtpClient` directly.

## UML diagrams

| Diagram | Shows | Use in interviews |
| --- | --- | --- |
| Class | Classes, fields, methods, relationships (association, aggregation, composition, inheritance) | The main LLD diagram |
| Sequence | Messages between objects over time | Walk through one use case |
| Use case | Actors and what they can do | Clarify scope |
| Activity | Workflow steps and decisions | Business processes |
| State | States of one object and transitions | Order: created → paid → shipped → delivered |

**Aggregation** vs **composition**: both are "has-a"; with composition the part can't exist without the whole (a room in a house), with aggregation it can (a player in a team).

## Design patterns

### Creational
| Pattern | Idea | Example |
| --- | --- | --- |
| Singleton | Exactly one instance | A configuration registry (use carefully — hidden global state, hard to test) |
| Factory method | A method decides which subclass to create | `NotificationFactory.create("sms")` |
| Abstract factory | Families of related objects | UI widgets for light/dark themes |
| Builder | Build complex objects step by step | `Pizza.builder().size(L).addTopping(...).build()` |
| Prototype | Clone an existing object | Copying a configured document template |

### Structural
| Pattern | Idea | Example |
| --- | --- | --- |
| Adapter | Make an incompatible interface fit | Wrap a third-party payment SDK behind your `Payment` interface |
| Decorator | Add behaviour by wrapping | Add logging or compression to a data stream |
| Facade | One simple interface over a complex subsystem | `OrderFacade.placeOrder()` calls inventory, payment, shipping |
| Proxy | Stand-in that controls access | Lazy-loading image, caching proxy |
| Composite | Treat a tree of objects uniformly | Org charts |

### Behavioural
| Pattern | Idea | Example |
| --- | --- | --- |
| Strategy | Swap algorithms at runtime | Pricing strategies: regular, holiday, member |
| Observer | Notify subscribers of changes | Stock price alerts, event listeners |
| Command | Wrap a request as an object | Undo/redo in an editor, job queues |
| State | Behaviour changes with internal state | Vending machine: idle, has-coin, dispensing |
| Template method | Fixed skeleton, customisable steps | Data import: read → validate → save, with different readers |
| Chain of responsibility | Pass a request along handlers | Support ticket escalation, middleware |
| Iterator | Traverse without exposing internals | Custom collection iteration |

## Quality attributes and the patterns behind them

- **Scalability**: stateless services, horizontal scaling, caching, sharding.
- **Reliability**: retries with backoff, timeouts, circuit breakers, idempotent operations.
- **Availability**: redundancy, health checks, failover, multiple zones.
- **Maintainability**: clear module boundaries, SOLID, tests.

## Common LLD practice problems

Parking lot, elevator system, library management, LRU cache, vending machine, chess, ride sharing, movie ticket booking, splitwise-style expense sharing, rate limiter, logger.

---

# Part 8 — System design patterns (OCR)

” Good. design

isn't just about
code. It's about

solving real-world
problems at scale:

“INTERVIEW =
PATTERN -

|- GUIDE —

 
   
   
   
  
   
   

 

 

 

     
 
 

APPLICATION

 

 

  

Bak SERVERS
BALANCER
c% a

 

 

 

— oY STORAGE
| MESSAGE QUEUE

es fs eS ea me el

meen WHAT YOU'LL LEARN

|
|
|
——>] Ey cache | |
|
|
|
|
|
|
|

 

 

    

REAL WORLD
EXAMPLES

SCALABILITY & RELIABILITY &
PERFORMANCE AVAILABILITY

DESIGN PATTERNS
EXPLAINED

SYSTEM DESIGN
FUNDAMENTALS

«@)

 

[ v Understand Patterns VW Apply the Right Solution Vv Build Scalable Systems ]

 

  
 

RL
eS Sela 3 LIKE AN ENGINEER. —


for more such amazing stuff!

a aaa Ee aa

 


 

 

iz
SINGLETON PATTERN (2) Factory PATTERN aS
c Singleton
Ensures a class has only [ ciat |» (getTnatance()) Creates objects without ca |
one instance and provides exposing the creation
a global point of access logic to the client.
to it. Product A Product B
: ‘ tion M ,
Use cases: Logger, Configure se “se Use cases: Notification System, Payment Gateway,
Cache, DB Connection Pool Vehicle Facto UI ¢ t
eae J L factory, omponents J
————— —=, = ————- _ —————
S
@® ——_ PATTERN Straigg @® « Onscever PATTERN
Defines a family of Untecfeee) Defines a one-to-many
algorithms, encapsulates execubet) dependency so thot
each one, and makes aes \ when one object changes
ea Lots a
are notified.
| Use cases: Payment Methods, Sorting Algorithms Use cases: Notification Service, Event Bus,
_ .* Pricing ear ee Calculation Stock Price Updates, Chat Applications
— —— <
(5) Buriper PATTERN (6) Decorator PATTERN ConcreteDecorator
. : 7 (operation())
Separates GEN Dynamically adds Component | _/ A
| of a complex object behavior / responsibilities Coperation()) {
from its representation. to objects without
modifying their code. Decorator
(operation())

5
z
S

TOP 10 MOST ASKED
*+ LLD DESIGN PATTERNS

*— EVERY SDE MUST KNOW —

“Good code is
not just working
code, it’s
well- desig ned
code.”

— +

Page 1 of 10

 

Wry Desien Patterns? Vy Rememser:
‘ f Vv Proven solutions to common design problems. Patterns are not about
a < v Improve code reusability, maintainability and scalability. copy-paste code.

v Reduce complexity and make code easy to understand.

  

They are obout solving

V Help you think like a senior engineer.

How To Use Tus Gurpe?

problems in the best
possible way.

 

 

Desten Frow (HiaH Levec)

 

© Understand the problem.
@ Identify where the pattern fits.
e Apply pattern and design the solution.

 

a 4. Apply

Patterns

| eae |

 

© Keep practicing with real-world L

So

SaaS anaes - THe Top 10 Desian PaTTeRNs

ee

 

 

 

 

 

 

 

 

 

 

 

: User Builder, SQL Query Builder,
HTTP Request Builder, Document Generator

 

7) ApapTeR PATTERN

 

 

 

 

Client |-—> ae
Allows incompatible ere
interfaces to work * |
together. Magee |. Adat
(Legacy class) (adaptee) |
|
Use cases: Third-party APIs, Payment Providers,

Legacy Systems, _ Database Migration

@) State PATTERN [ Context]
= Context

State
Allows an object to men!
alter its bochorter: when SOT CInterface)
2 internal state = ait
ee y

 

=

— be

 


for more such amazing stuff!

 

 

 

 

 

 

Coffee Machine, Pizza Toppings,
Logging, Compression, Encryption

Use cases:

  
    
  

Client |-—>

| ® onan Parrers

Encapsulates a request

 

as an object, thereby

  
   

Command
(execute())

letting you parameterize
clients with different
requests.

 

Undo/Rede, Task Scheduler,
Queue Processing, Remote Ce Controls

Use cases:

© CHAIN oF RESPONSIBILITY PATTERN

iy Gian ee rie 4

a chain of handlers until
one of them handles it.

&

2

 


os" > LLD DESIGN PROCESS <

+ 4

e— HOW TO SOLVE ANY LLD PROBLEM —

THe LLD Destan Steps .

 

“Plan your design
before you code,
~ ee sae

Page 2 of 10

 

 

-

 

 

\
REQUIREMENT IDENTIFY ENTITIES IDENTIFY
GATHERING & RESPONSIBILITIES RELATIONSHIPS
Cima
YAR? AS dT
v —_—
eh
Understand the Identify nouns Find associations
problem statement, | (entities) and what between entities
functional & non- each entity is (uses, has-a,
functional responsible for. belongs-to, etc.)
requirements.
XS wo J

 

 

 

 

a eeeaeerea
6) HANDLE EDGE

Cases & VALIDATIONS

iM T
* Class het
* Sequence Diagram
. Activity Diagram

 

 

 

. Draw UML DiaGcrams

* State Diagram (if needed)

DesIGN CLASSES

& INTERFACES

 

o—

 

 

 

 

Define classes,

attributes, methods

and interfaces

(6) DEFINE INTERACTIONS

(Low-Levet Fiow)

Define how objects
interact with each
other to complete
the functionality.

oe ee,

 

 

°
+ / &
1
!
!
1

RED

Review & REFACTOR (@) IMPLEMENTATION

(TRANSLATE To Cope)

</>

TESTING

 

 

Review the design for Now translate the Write unit tests and
improvements, remove design into clean, validate the design
duplications and maintainable and with different
simplify. extensible code. scenarios.

= \ }

 

© Key PRINCIPLES To FoLLow *&

 

 

 

 

 

 

 

 

 

*

SIMPLE Loose CouPLING HiGH CoHESION | | ENCAPSULATION | | ABSTRACTION REUSABILITY EXTENSIBILITY )
Keep design Objects should be | | Each class should! | Hide internal details! Focus on essential Design components Design in a way |
simple and independent and have a single and expose only details and hide | | that can be that can be easily
easy to have minimal responsibility and what is necessary. unnecessary reused in other extended without
understand dependencies. do it well. complexity. systems. modifying existing

R J | code. J

CHoosING OBjecTs - Tips RELATIONSHIP TYPES Common MULTIPLICITIES
—> Look for Nouns in the problem statement. e Association (uses) 1 > Exactly one

Example: (A) ; 0..4 — Zero or one

Problem: Design a Parking Lot System. © -Aggregstion. (hea-a) ¢ => Eero. or more
| Nee. pee 5 ‘ cy o— [8] 1..* —> One or more

:  ParkingLot, Vehicle, ParkingSpet,
Ticket, Payment, Entrance, Exit. * Composition (strong has-a) st 2 tee ot
(A) &— n ad Exactly n
(etme | |
s = responsibili . Example:

UV Avoid creating God classes. cy has *
Y ep tne | * Dy
V Program to interfaces, not implementations. (A) os > (B)

for more such amazing stuff!

SHHHHHKHKHHUKUHHHUKLHHYUUHVHHKLKLLKUYYUEG

 

 

 

System-level (Macro view)

Solution Architect

© Module-level (Micro view) “WHAT”,

“HOW”.

HLD answers

LLD answers

) echeton is Design is thinking
Cea 7 ILD VS LLD = ape ee
—w=s +
e— UNDERSTAND THE DIFFERENCE —e P
‘age 3 of 10
Aspect Hign Level Design (HLD) Low Level Design (LLD) ) : cal7
| Key TAKEAWAY “Q-
SG cnt © Overall system design * Detailed design of individual | |
and architecture. components and. classes. WD cx chad de big pichure.
Q Pscins © System components and * Classes, methods, attributes LLD is about the details.
their relationships. and their interactions. |
|

Modules, components, dota
flow, technologies.
Architecture Diagram,
Component Diagram,
Deployment Diagram.
Designing the architecture
of BookMyShow.

 

Developers / Designers

© Classes, objects, methods,
interfaces, relationships.

 

HLD: User Service, Driver Service,
Payment Service, Notification
Service, DB, APIs.

User class, Driver class,

Booking class, Payment class,

methods, attributes, relations.

© Class Diagram, Sequence
Diagram, Activity Diagram,
State Diagram.

e Designing the Booking, Payment
and Seat Management modules.

 

 

 

 

© TYPES

—¥

 

@ Cass DIAGRAM \® Sequence DraGRram

 

ClassName |
~ attributel: Type
~ attribute2: Type
+ method(): Type

 

 

 

 

 

Shows classes, attributes, Shows object interactions
methods and relationships. | | in chronological order.

 

 

oF DIAGRAMS IN LLD @

® \ Nene pins @ Sune ian (© use Case DraGRam

System
event
Use Case 1
a=) =
State B
erent Reber Use Case 3

 

  

Shows states of an object
and transitions between
them.

Shows functionalities
| From user's perspective.

Shows workflow and

business processes.

 

© Component DraGram @) DepLoyment DIAGRAM

 

 

Client Load

 

 

 

 

 

® PackaGe DIAGRAM © Sia Dracean @ (10) Oasect Dracram .

 

 

com.app | |

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Web UI >| APL Serica} R | Bat 4: msg)
Browser > ;
| r || : sot
bosey | gests Z ; 2: msg() J id= 202
1 ! ' ' ”
App Server 1| | App Server 2 pocadecs 4: meq() v pane DE
<=> v J
1] [eat] [roster | 3: mag()
Database. Server | ‘D
Shows system components | Shows physical deployment || Shows organization of Shows object interactions | Shows runtime objects and
and their dependencies. | F components | pkg and depend , | with ges. their current state.

Understand the requirements clearly.

Identify entities, attributes and responsibilities.
Choose the right objects and classes.

Apply SOLID principles.

Use = patterns where required.


for more such amazing

—— ss Tis fa. LD ee eee

 

v Drow diagrams to explain your design.

V Handle edge cases and exceptions.

V Keep the design extensible and maintainable.
V Communicate your thought process
ee

. LinkedIn & X
stuff! é | ©) - Gosertwinn

ne 2

Wuat 1s OOP?

7 00P CONCEPTS <

e— THE FOUNDATION OF LLD ——e

Object Oriented Programming (OOP) is a programming
paradigm based on the concept of “objects”, which can
contain data (attributes) and code (methods).

 

Z
@) ENCAPSULATION

Bundling data (attributes) and
methods that operate on the

Restrict direct access to some
components.

 

 

 

Account
- balance: double waa
=: pin: ink <-- Pre
ce data
+ deposit()
+ withdraw()

 

 

 

Example: Bank Account

dota into a single unit (class).

“aa

(@) Assreacrion ABSTRACTION

Hiding unnecessary details and

to the user.

 

Shape (abstraction)
+ draw(’)

 

 

 

 

Circle
+ draw()

 

+ draw()

 

 

 

 

 

 

 

Me at

Example: Shape, DB Connection

 

he

—e THE 4 Prtars of OOP

Benerits of OOP
V Modularity

V_ Reusobility
Vv Maintainability

@) INHERITANCE

Creating a new class from |
an existing class. The new
class (child) inherits properties
and behaviors of the existing
class (parent).

 

Vehicle (parent)
+ start()
+ stop()
t
Car (child)
+ start()

+ stop()
+ drive()

 

 

 

 

 

 

 

Example: Car is a Vehicle

 

Ciass vs Opsect

 

RELATIONSHIPS BETWEEN CLASSES

 

 

 

 

 

 

 

 

 

 

“Good design
begins aa
good classe:

cS.

Page 4 of 10

V Scalability
Vv Flexibility
V Real-world modeling

(4) PoLyMoRPHISM

The ability of an object to
take many forms. Same
interface, different

 

Payment (interface)
+ pay()

 

 

 

 

7 aR
-
- 1 .
c
1
wv

=
+ pay()

 

CardPayment

+ pay()

 

 

 

 

 

 

 

+ pay()

 

Example: Multiple Payment

| . Methods

OOP PrIncIPLe

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

© Class: Blueprint or template for creating objects. © Association (uses) (J) —> B) ” ‘ edulis
a. t reat objects as wor
+ Danes te am 6 tem * Aggregation (has-a) (A) entities Fen on what
Example: gs ' i
ries Objects © Composition (strong has-a) [A] o—[B) oa not how they do it
unter °
Student | st: Student | | 2: Student ¢ Inheritance (is-a) w™—->B |
creates \ 4
~ name: String | —————> | name ="Abhi"| | name = “Rohit” D = ms
~ rollNo: int rollNo = 404 rollNo = 102 " ( * a)-—+ (8) @
- study()
a Se NL, _S
Access Moptrters (VIsrBiLtty)
Sub Class Other 5 ae )
Modifier Same Class Same Package (Different P. ) (Non-Sub Class) Description
public Vv v vA v Accessible everywhere.
protected v v ¥ x ane F
| ¢-| ? | 3 : eee
private Vv x x x anti within the
x /
UML CLaAss NoTATION ~ Best PRACTICES REMEMBER:
ClassName <— Lass Name | V Fellow SOLID Principles. Good OOP design makes
Fe re ie < Attributes (Data) | | eZ ay sangha a. your code easy to
- attribute2: Type | | i " - understand, change
Teng JM in| Rope tenets | Ty

 

 


for more such amazing stuff!

  
  
   
     
   

   
 

 

D) © — Sadarscheton

ove” > SOLID PRINCIPLES ¢ 2.5.

e— BUILD STRONG, MAINTAINABLE DESIGNS —e = +
Page 5 of 10

 

Wuat 1s SOLID? Wuy iT Matters?
a — SOLID is a set of five design principles Vv Reduces coupling between classes
7\fS — that help us create code that is easier VY Improves code readability
to understand, maintain and extend. VY Enhances reusability and testability
v Makes the system easier to change and extend

 

-e THe 5 SOLID Principles e

 

 

 

 

 

 

     
 
    

  

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

aa CO >)
‘@) SINGLE (2) Open/Crosep 3) Liskov (4) INTERFACE (5) DEPENDENCY
RESPONSIBILITY Princrpte (OCP) SUBSTITUTION SEGREGATION INVERSION
Prrncrete (SRP) Princrpte (LSP) PrincrpLe (ISP) Princrpte (DIP)
A class should have only Software entities should be Objects of a superclass A class should not be High-level modules should
one reason to change, open for extension but || should be replaceable forced to implement not depend on low-level
| meaning it should have | | closed for modification. || with objects of its | interfaces it does not || modules. Both should
only one responsibility. | subclasses without use. depend on abstractions.
ua tli wectuclae
| Example: Example: raking es Example : Example:
oe Example :
calculateTotal() + draw) Bird. (class) + work(’) | (High-level module)
} = + fly) +)
Z \ a, + sleep()
class InvoicePrinter { i * Me A— PagnentGaboneny
printIn woice() v v me je *y Ccterfres)
} Circle Rectangle || || Sparrow (class)| ¥ “4 / \
+ draw() + draw() + fiy() Human Robot / .

 

 

 

 

 

 

 

 

 

 

 

 

| in (class) + work() + work()

(Sel se
+ sleep()

We can add new shapes Depend on abstraction

| | without. c citing cade, | Penguin is not a Bird. | aap Ste facet sal (interface), not on
A JL Pa specific. J concrete classes.

K
e Common OOP Concepts In LLD e

 

 

 

 

 

 

 

 

 

 

Crass | Oszect AtrriBuTe MetHop Constructor | ENCAPSULATION | ABSTRACTION | INHERITANCE | PoLYMORPHISM

Fe @ Hae KR 8 AAS

Blueprint for | Instance of a class. Properties of a | Functions or Special method to Binding data and methods Showing only essential Deriving new class One interface,

creating objects. dass. | behaviors. initialize objects. | together & restricting | details, hiding | from existing class. | many
| direct access. implementation. i
Example: Example : Example: Example: Example: Evasagins E k Example: Example:

class Car { } | Car cl = new Car(); String name; void start(); Cor() { } zi 4 ows class Bike extends Shape s = new
| privihe String name; | isterface Shope {}) ois} | Circtel);
s.draw();

 

 

 

Wuen To Use OOP in LLD?
V When the system is expected to grow and. change. ee \\ Design
VY When modeling real-world scenaries.

 

 

Remember: OOP is a tool, not a rule.
se Sota here A oe

 

 

} —————

for more such amazing stuff!

eae > UML DIAGRAMS ¢ 35:5

v4 e—- VISUALIZE, DESIGN & COMMUNICATE —e =

Page 6 of 10

 

Wuat 1s UML? Wuy UML?
oll z
= = UML (Unified Modeling Language) is a V Provides a common way to visualize systems
(+ — standard visual language used to model V Improves communication among team members
software systems. It helps in designing, V¥ Helps in understanding complex systems
visualizing and documenting systems. V Acts as a blueprint for developers

 

 

 

e Types of UML Diagrams ¢

 

 

*

 

 

 

 

 

 

 

 

 

 

 

 

(— fF fo
@ Cass DracraM (@ SEQUENCE flies: | ©) Activity Diacram @ State DIAGRAM 6) Use Case Dracram
Shows the static structure oa Shows the flow of activities || Shows different states of Shows system functionality
of the system — classes, in a time sequence. or business processes. an object and transitions from the user's perspective.
attributes, methods and between them.
relationships. System
ClassName
~ attribute: Type
ie
=e NEED
+ method): Type ee Case 3)
U: ' UV. ;
oe Heat ue fee oe Hoe Use ia ‘ Use i
of dl ond. their sje beast with a lees yer rontttions Capturing requirements
Fabio abies ee ae sas thes, business processes. of objects. and system scope.

 

WS. J J ' yy

 

 

ee f- We.
6) Component DiacraM | (7) Deptorment Dracras | ® (8) Packace Diacram — | | (9) Communication Diacran | (10) Oszect Dracram
Shows the components of || Shows the physical deployment|| Shows how packages are || Shows object interactions Shows the instances of

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

—. of artifacts on hardware organized and depend and the links between classes at a specific
| nodes. on each other. them. point in time.
4: msg()
bal Server ———> | 3
cs) ‘iss Bi 13
: R 4 obji: ClassA obj2: ClassB
- 20
. J 4: msg() id= 101 [77] id= 202
Database Package C adh [)) || Me Meee
Database msg
y= |
Use for: Use for: Use for: Use. for: Use for:
Ke \ dike
ree | lanous (in Crass Diagram) ———————— -—— Exampte ———~
f r =
Association (uses) (_}——>f] | ( VistBiLity NoTATIONS Kantian NoTATIONS ~
| ~ id: int
Aggregation (has-a) | + Public — Accessible everywhere 1 Exactly one ~ date: Date
Composition (strong has-a) [A }——{B ] | - Private ~ Accessible within case | | Or-4 Zero or one as
| * Zero or more 4
Inheritance (is-a) g >| B | | # Protected —- Accessible in class & 4..% Ginaior:reore *
| OrderItem
Dependency (depends on) [4}---->[B] | es = Necessiba ihie package mon Between m and n =
L n Exactly n eae ity: int

 

 

 

 

 

( Wuen To Use UML Dracram?

Y When the system has many related entities. eee Fi ( "Gied a
¥ When the system is expected to grow and change. iii \_ Design)
v¥ When we need reusability and extensibility. ce

a ee Se pe [ Remember: OAM tas eagle ‘Un & vay wow 2 ae wie

\ } =

or more such amazing stuff!

way ENE Ay LERLA|| |

 

 

ose” > DESIGN PATTERNS:

e— SOLUTIONS TO COMMO

 

“Patterns are
= proven solutions thot
\ a

oe

ian tal]

N PROBLEMS —e

 

rc
WaT ARE DESIGN PATTERNS?
\ 17 Design Patterns are general, reusable Types of Design Patterns (GANG oF Four)
= = solutions to commonly occurring problems L . ; .

Gy: in wofiwsere design. Thay ore: not finished © Creational Patterns — Object creation mechanisms.
designs - they are templates or blueprints e Structural Patterns — Object composition & relationships.
that —_ adapt to solve problems in oe Bick Rites = C sation bal objects.
your .

a

 

———————{—{—?—?— Sree «Tor 10 Most Acces LID Disin Parteens -——

 

T (® STRATEGY

PATTERN
Problem: Define a family of
algorithms, encapsulate each
one, and make them
interchangeable.
Tdea: Create algorithm
interfaces ond concrete
strategies.
Example: Payment Methods,
Sorting, Discount Calculation

\[@ Factory

PATTERN
bel Create objects
without exposing the
instantiation logic.
Tdea: Use a factory class or
method to create objects.

| Example: Payment Gateway,
| Notification, Vehicle Factory

PATTERN

Problem: Ensure a class has

only one instance and provide
@ global point of access to it.

@) Sineveron SINGLETON

 

Tdea: Make constructor private
and provide a static method.

| Example: Logger, Config
Manager, DB Connection

 

Factory | Cite
(type) -
+ execute()

 

 

 

 

 

f=
(4) OBSERVER

 

‘© Buruper |

PATTERN PATTERN
Problem: Define a one-to-many Problem: Construct complex |
| abjects step by step.

| dependency so that when one
object changes state, all ts ;
sie neleds | : Separate construction
pn | of a complex object from its
Sens eee ener een Example: User Builder,
Example: Notification Service, HTTP Request, SQL Builder
Event Bus, Stock Updates

Director
+ construct()

 

 

 

& gm
(ms ... ~ G > 7 Sie
(6) Decorator } @ ADAPTER VO Commanb (9) State CHAIN OF
PATTERN PATTERN || PATTERN PATTERN RESPONSIBILITY
Problem: Add new behavior Problem: Make incompatible Problem: Encapsulate a request PATTERN

to an object dynamically | interfaces werk together. as an object, thereby letting
without altering its structure. you parameterize clients with
Idea: Create ‘on adapter class || £7. Aiiuek aah

Idea: Wrap the object with that conerts one interface

| decorators that add into another. | Idea: Represent requests os
responsibilities. Eniniplas: Thardspactsy die objects and execute them.
Example: Coffee Machine, | Payment Providers, Legacy Systems| Example: Undo/Redo, Task
Pizza, Toppings, Logging | Scheduler, Queue Proctssng

 

interfaces

 

 

 

 

 

 

Problem: Allow an object to
alter its behavior when its
internal state changes.
Idea: Create state classes
on state.

Example: ATM Machine,
Elevaler, Vending Machine

Problem: Avoid coupling the
sender of a request to its
receiver by giving more than
one object a chance.

   
  
    

 

 

 

 

 

 

PATTERN SELECTION GUIDE

 

 

 

 

 

 

 

 

Best Practices
i Situation | _— Use Pattern vs aes
Object creation logic complex || Factory | V Program to interfaces, not implementations.
One-to-many dependency Observer | DG
= z = V Follow SOLID principles.
Add behavior dynamically Daaarater V Choose the right pattern, not any pattern.
Incompatible interfaces Adapter VY Don't overuse patterns.
Encapsulate a request Command 7
Object behav aie State V Document pattern usage with examples.
Pass request along a chain Chain of Responsibilily ————

 

 

 

 

 
  

   

REMEMBER:
Design patterns are not magic.
They are experience from
Use the right pattern at the
right time to build scalable

 
   
       
   

 


for more such amazing stuff!


rs oh” = DESIGN PATTERNS< ===

@— SOLUTIONS TO COMMON PROBLEMS -—e ge 2

 

 

 

Page 8 of 10 }
3 Way Use Destan PATTERNS?
W177 Proien schitins  cammmon. problanie. PaTTERN CATEGORIES (GANG oF Four)
=~ } Pa E Vv Improve code reusability and readability. © Creational Patterns — How objects are created.
i. V Moke code easier to understand ond maintain. | | ¢ c1 tl Patterns — hi eis eageat
aes ~ ne @ Behavioral Patterns — How objects communicate.
Vv Enable communication among developers.

 

ed (@ SineteTon || (2) Factory \(® Stratesy | (4) Osserver ‘© BUILDER

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

> PATTERN PATTERN PATTERN PATTERN PATTERN

Problem: Ensure a class has Problem: Create objects Problem: Define a family of Problem: Define a one-to-many Problem: Construct complex
i only one instance and provide | | without exposing the algorithms, encapsulate each | | dependency so that when one objects step by step. Separate
=) a global point of access to it. | | instantiation logic. one, and make them object changes state, all its construction from

interchangeable. | | dependents are notified. representation.

ean | SSS See ssesrass || csessaes sss |p sateen | | -------------------00 || tot t ttt
=~ ) s 5 ‘ Example:

Example: Example: Example: || Example: :

Logger, Config Manager, | | Payment Gateway, Notification, || Payment Methods, Sorting | Notification Service, Event Bus, || se" Bulaet> HTTP Request
= ) DB Connection Vehicle Factory Algorithms, Discount Calculation | Stock Price Updates Frailler
a | || Content
ED sgiten | aes mak

~ instance <-> + create type) + iene)

> + getInstance() 3

 

 

 

 

 

 

 

 

 

 

 

 

> ys
> J| eS

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

3 ©) Decorator (@ _ Abarter ® Comman @ State CHAIN OF
PATTERN PATTERN PATTERN PATTERN RESPONSIBILITY
Problem: Add new behavior Problem: Make incompatible Problem: Encapsulate a request Problem: Allow an object to PATTERN
= } to an object dynamically interfaces work together. as an object, thereby letting | alter its behavior when its Problem: Avoid coupling the
without altering its you parameterize clients with | internal state changes. sender of a request to its
ba different requests, receiver by giving more than
> Example: Example: Example: Example:
Coffee Machine, Pizza | Third-party APIs, Payment Undo/Redo, Task Scheduler, ATM Machine, Elevator, |
> Toppings, Logging Providers, Legacy Systems | Queue Processing || Vending Machine
Lemperee Target Command
3 me | MSS]
+ request() State
~ state: State >| « handle)
D> [aa] (ee conteres) | fang [LS
Component + operation() | dated + eanexte() = fe i
Y
Concrete EE v |
Receiver ConcreteStateA | | ConcreteStateB
(= LE |S =]

 

 

 

 

 

 

 

—— PATTERN SELECTION GuIDE ——\

: _ Situation Use Pattern
Create objects based on type Factory

->
=)
bi | Metis sate, ere et [Stes
3
>

    

Best Practices

Program to interfaces, not implementations.
Follow SOLID principles.

Choose the right pattern, not any pattern.
Don't overuse patterns.
Understand. the: problem: before: the: paktern:
Document pattern usage with examples.


for more such amazing stuff! j S=—

 

REMEMBER:
tr Patterns are tools, not rules.
* i pattern in the right

 

 

 

 

| Builder
| Incompatible interfaces Adapter

Request as an object L Command

Behavior changes with state State

 

 

 

 

 

 

 

|
&
| ih
le | |
| if |
|
KKRLVREGSA LS

---

---

# Part 10 — Detailed notes: fundamentals, trade-offs and architecture

These notes explain each core concept, why it matters, and a worked example you can use in an interview. Each section ends with the question to ask yourself when you design a system.

## 10.1 Scalability
**What:** the ability of a system to handle more load by adding resources, without a redesign.
**Two directions:**
- *Vertical scaling* (scale up): a bigger machine. Simple, but there is a hard ceiling and a single point of failure.
- *Horizontal scaling* (scale out): more machines behind a load balancer. Harder (state, consistency) but nearly unlimited.
**Example:** a URL shortener that serves 100 requests per second on one server. To reach 10,000 requests per second, run many stateless app servers behind a load balancer, and scale the database separately with replicas and caching.
**Ask:** where is the bottleneck, and can the component be made stateless?

## 10.2 Availability
**What:** the share of time the system is up and answering correctly, usually written as a percentage (for example 99.9%, about 8.7 hours of downtime a year).
**How to get it:** remove single points of failure, add redundancy across machines and availability zones, fail over automatically, and deploy in small steps.
**Example:** two app servers in different zones behind a health-checked load balancer. If one zone fails, traffic moves to the other.
**Trade-off:** higher availability usually costs more money and more complexity.

## 10.3 Latency and throughput
- **Latency:** time for one request to complete. Measured in milliseconds, often as percentiles (p50, p99), since averages hide slow requests.
- **Throughput:** how much work completes per unit of time, such as requests per second.
- They can pull in opposite directions. Batching raises throughput but adds latency for each item.
**Ask:** is the user waiting for this response, or is it background work?

## 10.4 CAP theorem
In a distributed data store, during a network partition you must choose between **consistency** (every read sees the latest write) and **availability** (every request gets a response). Partitions happen, so the real choice is what the system does when they do.
- **CP systems** refuse or delay some requests to stay consistent (for example, a bank ledger).
- **AP systems** keep answering and reconcile later (for example, a shopping cart or a like counter).
**Example:** a banking transfer should not show a balance that is out of date, so choose CP for that data. A product view counter can tolerate small errors, so choose AP.

## 10.5 Load balancers
A load balancer spreads incoming traffic across servers and removes unhealthy ones from rotation. Common algorithms:
1. **Round robin:** each server in turn. Simple, assumes equal servers and equal requests.
2. **Weighted round robin:** a bigger server gets a bigger share.
3. **Least connections:** send to the server with the fewest active connections. Good when requests take different times.
4. **Least response time:** send to the fastest server right now.
5. **IP hash:** the same client goes to the same server, useful for some session handling.
**Layers:** a layer-4 balancer routes by IP and port, and a layer-7 balancer routes by HTTP content, such as path or headers.

## 10.6 Databases
Choose a database by access pattern, not by habit.
- **Relational (SQL):** tables, joins, transactions. Best for structured data and strong consistency.
- **NoSQL:** flexible schemas, built to scale out. Types: key-value, document, wide-column, graph.
- **In-memory:** very fast, usually for caches or sessions, and data can be lost if not persisted.
- **Graph:** relationships are first-class, such as social graphs or recommendations.
- **Time-series:** optimized for timestamped metrics, such as sensor or monitoring data.
- **Spatial:** indexes location data, such as "nearest driver".
**Ask:** what are the main queries, how much data is there, and how strict must consistency be?

## 10.7 CDN (content delivery network)
A CDN keeps copies of static content (images, video, scripts) in servers close to users. A request goes to the nearest edge server, which serves a cached copy, or fetches it from the origin on a miss.
**Benefits:** lower latency, less load on the origin, and protection against traffic spikes.
**Example:** a video platform stores its files on an origin server and serves most viewers from edge servers in their own region.

## 10.8 Message queues
A queue stores messages between a producer (sender) and consumers (receivers). The producer does not wait for the consumer.
**Benefits:** it absorbs traffic spikes, decouples services, and retries failed work.
**Delivery:** at-most-once (may lose), at-least-once (may repeat, so consumers must be idempotent), exactly-once (hard, usually approximated).
**Example:** an order service puts "order placed" on a queue, and the email, inventory and analytics services each read it independently.

## 10.9 Rate limiting
Limits how many requests a client can make, to protect the service and stop abuse. Algorithms:
1. **Token bucket:** tokens refill at a steady rate. A request uses a token, so short bursts are allowed up to the bucket size.
2. **Leaky bucket:** requests leave at a constant rate, which smooths traffic but can delay bursts.
3. **Fixed window counter:** count requests per fixed time window. Simple, but can allow double bursts at the window edges.
4. **Sliding window log:** store each request time. Accurate, but uses memory.
5. **Sliding window counter:** blends two fixed windows. A good balance of accuracy and cost.
**Where:** at the API gateway, or per user, IP or API key, usually with a shared store such as Redis so every server sees the same count.

## 10.10 Database indexes
An index is a separate sorted structure (often a B-tree) that lets the database find rows without scanning the whole table.
**Costs:** extra storage, and slower writes because each index must be updated.
**Rule of thumb:** index columns used in WHERE, JOIN and ORDER BY, and check the query plan to confirm the index is used.

## 10.11 Caching
A cache keeps frequently read data in fast storage.
**Write strategies:**
- *Cache-aside:* the app checks the cache, and on a miss loads from the database and fills the cache. Most common.
- *Read-through:* the cache itself loads data on a miss.
- *Write-through:* writes go to the cache and the database together. Consistent, but slower writes.
- *Write-back:* writes go to the cache first and are flushed to the database later. Fast, but data can be lost if the cache fails.
**Eviction policies:** LRU (least recently used), LFU (least frequently used), FIFO (oldest first), TTL (expires after a set time).
**Hard part:** cache invalidation. Stale data is the usual bug.

## 10.12 Consistent hashing
Used to assign keys to servers so that adding or removing a server moves only a small share of keys.
**How:** hash both servers and keys onto a ring. A key belongs to the first server clockwise from its position. Virtual nodes (several points per server) spread load evenly.
**Example:** a cache cluster with 10 nodes. Adding an eleventh node moves about 1/11 of keys, not all of them as simple modulo hashing would.

## 10.13 Database sharding
Sharding splits one large dataset across several databases by a shard key (for example, user ID or region).
**Choose the key carefully:** a good key spreads data and load evenly. A bad key creates "hot" shards.
**Costs:** cross-shard joins and transactions are hard, and resharding is painful. Use sharding after replicas and caching are not enough.

## 10.14 Consensus algorithms
Consensus lets a group of nodes agree on a single value even when some nodes fail.
- **Paxos:** the classic algorithm. Correct but hard to understand and implement.
- **Raft:** designed to be easier to understand. Elects one leader that orders all changes, and commits a change once a majority of nodes store it.
**Example:** etcd and many coordination services use Raft to agree on configuration.

## 10.15 Proxy servers
- **Forward proxy:** sits in front of clients. It hides client identity and can filter or cache outgoing requests.
- **Reverse proxy:** sits in front of servers. It handles TLS, caching, compression and routing, and hides the backend servers.

## 10.16 Heartbeats
A node sends a small periodic "I'm alive" message. If heartbeats stop for a set time, the node is marked as failed.
**Trade-off:** short timeouts detect failures fast but cause false alarms; long timeouts are safer but slow to react.

## 10.17 Checksums
A checksum is a short value computed from data (for example, a hash). The receiver recomputes it to detect corruption in transit or on disk.
**Example:** a downloaded file whose checksum does not match the published value should be discarded.

## 10.18 Service discovery
In a microservice system, instances start, stop and move. A service registry records where each service is running. Clients ask the registry (or a DNS-based system) for a healthy instance instead of using fixed addresses.
**Example:** the payment service registers its address on startup, and the order service looks it up by name.

## 10.19 Bloom filters
A probabilistic set that answers "definitely not in the set" or "possibly in the set".
**How:** a bit array plus several hash functions. Adding sets bits; checking that all bits are set means "possibly present".
**Trade-off:** no false negatives, but false positives can happen. Use it to avoid expensive lookups, such as checking whether a URL was already crawled.

## 10.20 Gossip protocol
Nodes share state with a few random peers at regular intervals. Information spreads through the cluster like a rumour and reaches every node after a few rounds.
**Benefits:** no central coordinator, and it tolerates failures well.
**Example:** a cluster learns which nodes are down by gossiping membership lists.

## 10.21 Trade-offs
- **Vertical vs horizontal scaling:** simplicity against limitless growth.
- **Strong vs eventual consistency:** strong gives correct reads at the cost of latency and availability; eventual is faster but reads can be stale for a while.
- **Stateful vs stateless:** stateless servers are easy to scale and replace; stateful ones avoid repeated lookups but need session affinity or sticky storage.
- **Read-through vs write-through cache:** see 10.11.
- **SQL vs NoSQL:** structure and joins against flexible scaling and schema changes.
- **REST vs RPC:** REST uses resources and HTTP verbs and is widely understood; RPC calls named operations and is often faster and more typed.
- **Synchronous vs asynchronous:** sync is simple to reason about; async improves responsiveness and throughput but adds complexity.
- **Batch vs stream processing:** batch gives complete results with high latency; streams give results in near real time.
- **Long polling vs WebSockets:** long polling is simple, but each update costs a new request; WebSockets keep one two-way connection open.
- **Normalization vs denormalization:** normalized data avoids duplicates; denormalized data makes reads faster but must be kept in sync.
- **TCP vs UDP:** TCP guarantees order and delivery at the cost of latency; UDP is faster and lossy, which suits video calls and games.

## 10.22 Architectural patterns
1. **Client-server:** clients request, servers respond. The basis of most web apps.
2. **Microservices:** many small services, each owning its data and deployed independently. Gains team independence; costs network calls, tracing and operations.
3. **Serverless:** functions run on demand in a managed cloud. Little server management and pay per use; limits on run time and cold starts.
4. **Event-driven:** services publish events and others react. Loose coupling, but flows are harder to follow and debug.
5. **Peer-to-peer:** nodes act as both client and server with no central server, such as file sharing. Resilient, but discovery and trust are harder.

## 10.23 Interview template
1. **Clarify requirements.** Functional (what the system does) and non-functional (scale, latency, availability, consistency).
2. **Estimate capacity.** Users, requests per second, storage, bandwidth.
3. **Sketch the high-level design.** Clients, load balancer, application servers, cache, database, queues.
4. **Deep-dive two or three components.** Data model, APIs, scaling, failure handling.
5. **Discuss trade-offs and what you would change at 10× scale.**

---

# Part 11 — Detailed notes: databases

## 11.1 SQL and relational databases
A relational database stores data in tables with fixed columns. Rows are linked by keys, and you query them with SQL. Its strengths are structure, joins, and transactions.
**Use when:** data has clear relationships (customers, orders, products), you need joins, and correctness matters more than raw write speed.
**Example:** an e-commerce schema with `customers`, `orders` and `order_items`. A report that totals each customer's spend for the month is a join plus a group-by.

## 11.2 NoSQL databases
NoSQL covers systems that trade fixed schemas and joins for flexibility and horizontal scale. The main shapes are key-value, document, wide-column, and graph.
**Use when:** the access pattern is known and simple (fetch by key), the schema changes often, or the data must spread across many machines.
**Trade-off:** you usually model data around your queries in advance, and cross-record consistency is weaker.

## 11.3 ACID transactions
A transaction groups several operations into one unit. ACID guarantees:
- **Atomicity:** all operations succeed or none do.
- **Consistency:** the database moves from one valid state to another, respecting constraints.
- **Isolation:** concurrent transactions do not see each other's half-finished work.
- **Durability:** once committed, the data survives a crash.
**Example:** a transfer debits one account and credits another. Atomicity prevents money from disappearing if the process crashes between the two steps.

## 11.4 BASE
BASE is the looser model many distributed NoSQL systems use:
- **Basically available:** the system keeps responding, possibly with stale data.
- **Soft state:** data can change over time even without new input, as replicas catch up.
- **Eventually consistent:** replicas converge once writes stop.
**Use when:** availability and scale matter more than seeing the latest value immediately, such as a view counter or a social feed.

## 11.5 Normalization
Normalization splits data into related tables so each fact is stored once. It removes update anomalies: change a customer's address in one place, not in every order.
**Normal forms, briefly:** first (atomic values), second and third (no partial or transitive dependencies on keys).
**Trade-off:** normalized schemas need joins, which cost time at large scale.

## 11.6 Denormalization
Denormalization deliberately stores some duplicate data to make reads faster.
**Example:** store `customer_name` on each order so a list of recent orders needs no join. The cost is that a name change must update the copies, or you accept that old orders keep the old name.
**Rule:** normalize first for correctness, then denormalize the few read paths that are proven slow.

## 11.7 Indexes
An index is a sorted structure, usually a B-tree, that maps column values to row locations.
**Benefit:** a lookup on an indexed column costs about log(n) comparisons, instead of a full scan.
**Costs:** extra storage, and each insert, update or delete must also update every index.
**Rule:** index the columns in WHERE, JOIN and ORDER BY clauses, and check the query plan to confirm the index is used.

## 11.8 Composite index
An index on more than one column, such as `(country, city, age)`. It helps queries that filter on the leading columns in order.
**Rule:** put the equality columns first and the range column last. A query filtering only on `city` cannot use an index whose first column is `country`.

## 11.9 Covering index
An index that contains every column a query needs, so the database can answer from the index alone without reading the table.
**Example:** an index on `(user_id, created_at)` serves `SELECT created_at FROM events WHERE user_id = ?` without touching the table rows.

## 11.10 Clustered index
The table's rows are physically stored in the order of the clustered key. A table can have only one clustered index, usually the primary key.
**Effect:** range scans on the key are very fast, but inserts in the middle of the order can be slower.

## 11.11 Transactions and isolation levels
Isolation levels trade correctness against concurrency:
1. **Read uncommitted:** can see uncommitted changes (dirty reads). Rarely used.
2. **Read committed:** sees only committed data, but a value can change between two reads in one transaction.
3. **Repeatable read:** the same row reads the same value throughout the transaction.
4. **Serializable:** behaves as if transactions ran one after another. Safest, slowest.
**Anomalies to know:** dirty read, non-repeatable read, phantom read, and write skew.

## 11.12 Locks
Locks stop two transactions from changing the same data at once.
- **Shared (read) lock:** many readers can hold it.
- **Exclusive (write) lock:** one writer, no readers.
**Risk:** deadlock, where two transactions each wait for a lock the other holds. Databases detect it and abort one transaction.

## 11.13 MVCC
Multi-version concurrency control keeps several versions of each row. Readers see a consistent snapshot without blocking writers, and writers do not block readers.
**Example:** a long analytics query sees the data as it was when the query started, while new orders keep arriving.
**Cost:** old versions must be cleaned up (vacuumed) over time.

## 11.14 Replication
Replication keeps copies of the same data on several servers.
**Benefits:** read scaling, failover when a server dies, and copies closer to users.
**Modes:** synchronous (the write waits for replicas, safer but slower) and asynchronous (faster, but a failover can lose the newest writes).

## 11.15 Leader-follower
One node (the leader) takes all writes. Followers copy its changes and serve reads.
**Failover:** if the leader fails, a follower is promoted. The hard part is choosing the new leader without two leaders at once.
**Trade-off:** reads from followers may be slightly stale (replication lag).

## 11.16 Multi-leader
Several nodes accept writes, usually in different regions. Each leader replicates its changes to the others.
**Benefit:** writes stay local and fast, and a regional outage does not stop writes elsewhere.
**Problem:** the same row can be updated in two places at once. You need a conflict-resolution rule, such as last-write-wins or merging.

## 11.17 Read replicas
Extra copies used only for reads. They offload the primary database, which keeps handling writes.
**Caveat:** a user who just wrote something may read a stale copy. Route that user's reads to the primary for a short time.

## 11.18 Sharding
Sharding splits one large dataset across several databases by a shard key.
**Choose the key well:** user ID or region often spreads load evenly. A key with few values, such as country, creates hot shards.
**Costs:** cross-shard joins and transactions are hard, and resharding moves data.
**Rule:** use sharding after caching, indexing and read replicas have failed to keep up.

## 11.19 Partitioning
Partitioning splits a table into pieces inside one database, often by date range. Queries that filter on the partition key read only the relevant pieces.
**Example:** a `sales` table partitioned by month. A query for last month reads one partition, and old months can be dropped cheaply.
**Difference from sharding:** partitioning stays on one server, sharding spans servers.

## 11.20 Database scaling
Scale in this order, starting with the cheapest:
1. Add indexes and fix slow queries.
2. Add a cache in front of reads.
3. Add read replicas.
4. Scale the primary vertically.
5. Partition large tables.
6. Shard across servers.
Each step adds complexity, so move to the next only when measurements show the need.

## 11.21 Connection pool
Opening a database connection is expensive. A pool keeps a set of open connections and lends them to requests.
**Tuning:** too few connections make requests wait; too many overload the database. A common starting point is a small pool per application instance, sized to the database's capacity.

## 11.22 Query optimization and slow queries
- **Slow query:** one that takes longer than an agreed threshold. Log them and review the worst.
- **Optimization steps:** select only needed columns, add or fix indexes, avoid functions on indexed columns in WHERE, and limit result size.
- **Example:** `WHERE YEAR(created_at) = 2025` cannot use an index on `created_at`. `WHERE created_at >= '2025-01-01' AND created_at < '2026-01-01'` can.

## 11.23 EXPLAIN
EXPLAIN shows the plan the database will use: which indexes, what join order, and estimated rows. Use it before and after a change to confirm the index is used and the estimate is close to reality.

## 11.24 Specific databases
- **PostgreSQL:** a full-featured relational database with strong SQL support, JSON columns, and extensions. A safe default for many applications.
- **MongoDB:** a document database storing flexible JSON-like documents. Good when each record has a different shape.
- **Redis:** an in-memory key-value store with rich data types. Used for caching, sessions, rate limits and queues.
- **Cassandra:** a wide-column store built for very high write volume across many nodes, with tunable consistency.
- **DynamoDB:** a managed key-value and document service that scales automatically. You design access patterns around partition keys.
- **Elasticsearch:** a search engine that builds inverted indexes for full-text search and log analytics.
- **Neo4j:** a graph database where relationships are stored directly. Good for social graphs and fraud rings.
- **Time-series databases:** optimized for timestamped metrics, with compression and fast range queries by time.
- **Vector databases:** store embeddings and find the nearest ones, used for semantic search and recommendations.

**Choosing:** start from the query pattern, then the consistency need, then the scale. Pick the simplest store that meets all three.

---

# Part 12 — Detailed notes: caching

## 12.1 Why cache
A cache stores the result of an expensive operation in faster storage so the next request can skip the work. It cuts latency and protects the database from load.
**Rule:** cache data that is read often, changes rarely, and can be a little stale.

## 12.2 Cache layers
- **Browser cache:** the client keeps responses (images, scripts) and reuses them.
- **CDN cache:** edge servers keep static content near users.
- **Application cache:** an in-process map inside one service, fastest but not shared.
- **Distributed cache:** a shared store such as Redis or Memcached used by many servers.
- **Database cache:** the database's own buffer pool keeping hot pages in memory.

## 12.3 Redis and Memcached as caches
- **Redis:** rich data types, persistence options, replication, and TTLs. Good default.
- **Memcached:** simple key-value, multi-threaded, no persistence. Good for pure, disposable caching.

## 12.4 Cache-aside
The application checks the cache first. On a miss it reads the database, writes the result to the cache, and returns it.
**Example:** `GET product:42` checks Redis; on a miss it loads the row and stores it with a TTL.
**Risk:** a write can leave the cache stale until the entry expires or is deleted. Delete the key on write.

## 12.5 Write-through
Every write goes to the cache and the database together. Reads are always fresh.
**Cost:** writes are slower, and rarely read data also fills the cache.

## 12.6 Write-back
Writes go to the cache first and reach the database later, in batches.
**Benefit:** very fast writes.
**Risk:** data is lost if the cache fails before the flush.

## 12.7 Write-around
Writes bypass the cache and go straight to the database. The cache fills only on reads.
**Use when:** data is written once and read rarely, so caching writes would waste space.

## 12.8 TTL
A time-to-live expires an entry after a set time. It bounds staleness and memory use without perfect invalidation.
**Choice:** short TTL for fast-changing data (prices), long TTL for stable data (country lists).

## 12.9 Eviction policies
When the cache is full, something must go.
- **LRU:** evict the least recently used. A good general default.
- **LFU:** evict the least frequently used. Better when popularity is steady.
- **FIFO:** evict the oldest insertion. Simple but ignores usage.

## 12.10 Cache stampede
When a hot key expires, many requests miss at once and all hit the database.
**Fixes:** request coalescing (one request rebuilds, the rest wait), early refresh before expiry, and jittered TTLs.

## 12.11 Cache penetration
Requests for keys that do not exist always miss and always hit the database.
**Fixes:** cache negative results for a short time, and reject obviously invalid keys early. A Bloom filter can screen out missing keys cheaply.

## 12.12 Cache avalanche
Many keys expire at the same moment, or the cache cluster fails, and the database receives a flood.
**Fixes:** randomize TTLs, spread expirations, keep a warm standby cache, and rate limit database access.

## 12.13 Bloom filter
A compact probabilistic set. It answers "definitely not present" or "possibly present", with no false negatives but some false positives.
**Use:** skip a database lookup for keys the filter says are absent.

## 12.14 Consistent hashing
Keys and servers are placed on a ring, and each key belongs to the next server clockwise. Adding or removing a server moves only the keys between it and its neighbour.
**Virtual nodes** give each server several points on the ring, which evens out the load.
**Example:** a cache cluster grows from 10 to 11 nodes and moves roughly one-eleventh of the keys.

## 12.15 Cache invalidation
Keeping cached data correct after writes is the hardest part.
**Options:** delete the key on write (cache-aside), update the key on write (write-through), or rely on TTLs for data where a short delay is acceptable.

---

# Part 13 — Detailed notes: messaging and events

## 13.1 Message queue
A queue holds messages from a producer until a consumer takes them. Each message is usually handled by one consumer.
**Benefits:** smooths traffic spikes, decouples services, and allows retries.
**Example:** an upload service queues a thumbnail job; a pool of workers processes jobs as capacity allows.

## 13.2 Pub/sub
Publishers send messages to a topic, and every subscriber receives its own copy.
**Use:** one event (order placed) that several services react to independently.

## 13.3 Producers and consumers
- **Producer:** creates messages and decides their key and destination.
- **Consumer:** reads messages, processes them, and acknowledges success.
**Rule:** acknowledge after processing, not before, or a crash loses work.

## 13.4 Partitions
A topic is split into partitions. Messages with the same key go to the same partition, which keeps their order. Consumers in a group share partitions, so more partitions allow more parallel consumers.

## 13.5 Replication in messaging
Each partition is copied to several brokers. If the leader broker fails, a replica takes over, so messages survive a broker crash.

## 13.6 Delivery guarantees
- **At-most-once:** send and forget. Messages can be lost, never duplicated.
- **At-least-once:** retry until acknowledged. Messages are never lost, but may repeat.
- **Exactly-once:** each message takes effect once. In practice it is built from at-least-once delivery plus idempotent processing or transactions.
**Rule:** design consumers to be idempotent so repeats are harmless.

## 13.7 Idempotency
An operation is idempotent if repeating it has the same effect as doing it once.
**Technique:** store a unique request or message ID, and skip messages whose ID was already processed.

## 13.8 Dead-letter queue
A separate queue for messages that keep failing after retries. It stops a poison message from blocking the queue and keeps it for inspection.

## 13.9 Ordering
Order is guaranteed only within one partition or queue. Global ordering across partitions is expensive and rarely needed; design so related events share a key.

## 13.10 Event-driven architecture
Services publish events describing what happened, and others react. Components are loosely coupled, and new consumers can be added without changing producers.
**Cost:** flows are spread out, so debugging and tracing need extra tooling.

## 13.11 Event sourcing
Store every change as an immutable event, and rebuild the current state by replaying them.
**Benefits:** a full audit trail, and the ability to rebuild any past state.
**Cost:** replay and schema changes need care.

## 13.12 CQRS
Command Query Responsibility Segregation uses separate models for writes and reads. The read model is shaped for queries and updated from events.
**Use when:** read and write loads or shapes differ a lot.

## 13.13 Saga
A saga runs a distributed business process as a sequence of local steps. Each step has a compensating action that undoes it if a later step fails.
**Example:** book a flight, book a hotel, charge the card. If the charge fails, cancel the hotel, then cancel the flight.

## 13.14 Transactional outbox
To publish an event reliably, write it to an outbox table in the same database transaction as the business change. A separate process reads the outbox and publishes to the queue.
**Benefit:** the event is never published for a change that rolled back, and never lost for a change that committed.

## 13.15 Specific messaging systems
- **Kafka:** a distributed, durable, partitioned log. Consumers read at their own pace and can replay history.
- **RabbitMQ:** a broker with flexible routing through exchanges and queues. Good for task queues.
- **ActiveMQ:** a mature broker supporting many protocols.
- **Amazon SQS:** a managed queue with simple pricing and no servers to run.
- **Pulsar:** a distributed system separating serving from storage, with multi-tenancy and geo-replication.

**Choosing:** use a queue for work distribution, pub/sub or a log for events that many consumers need, and Kafka-style logs when replay matters.

---

# Part 14 — Detailed notes: networking and the web

## 14.1 The OSI model
A layered model of network communication: physical, data link, network (IP), transport (TCP/UDP), session, presentation, and application (HTTP). Each layer uses the one below it. Use it to locate a problem: a DNS failure is an application-layer issue, a dropped packet is a transport or network issue.

## 14.2 IP addresses and ports
An IP address identifies a host on a network. A port identifies a service on that host (443 for HTTPS, 5432 for PostgreSQL). A connection is identified by the pair of addresses and ports on each end.

## 14.3 TCP
TCP gives reliable, ordered delivery. It sets up a connection with a handshake, retransmits lost packets, and keeps data in order.
**Cost:** extra round trips before the first byte, and head-of-line blocking when a packet is lost.
**Use when:** correctness matters more than the last few milliseconds (APIs, file transfer, databases).

## 14.4 UDP
UDP sends datagrams with no connection and no delivery guarantee.
**Use when:** timeliness matters more than completeness, such as live video, voice, and games.

## 14.5 HTTP
HTTP is a request-response protocol on top of TCP. A request has a method (GET, POST, and so on), a path, headers and an optional body. Responses carry a status code (200, 404, 500) and headers.
**Key property:** HTTP is stateless. Anything that must persist across requests is carried in cookies, tokens or server-side storage.

## 14.6 HTTPS and TLS
HTTPS is HTTP over TLS. TLS encrypts traffic, authenticates the server with a certificate, and detects tampering.
**Handshake, briefly:** the client and server agree on keys, the server proves its identity, and then all data is encrypted.
**SSL** is the older predecessor of TLS. The name remains in common use, but modern systems run TLS.

## 14.7 HTTP/2
HTTP/2 multiplexes many requests over one TCP connection, compresses headers, and allows server push.
**Limit:** a lost TCP packet still stalls every stream on that connection.

## 14.8 QUIC and HTTP/3
QUIC runs over UDP and implements reliability, encryption and multiplexing itself. A lost packet only stalls the stream it belongs to. HTTP/3 is HTTP over QUIC.
**Benefit:** faster connection setup and better behaviour on lossy mobile networks.

## 14.9 Sockets
A socket is the endpoint a program uses to send and receive data on a connection. Client and server each hold a socket; WebSockets and most networking APIs are built on them.

## 14.10 DNS
DNS maps names (example.com) to addresses. A resolver walks the hierarchy (root, top-level domain, authoritative server) and caches answers for their TTL.
**Record types:** A and AAAA (IPv4 and IPv6 addresses), CNAME (alias), MX (mail), TXT (verification and policy).
**Design tip:** lower the TTL before a planned move, so clients pick up the new address quickly.

## 14.11 Content delivery networks
A CDN places copies of content on edge servers near users. A request goes to the nearest edge, which serves from cache or fetches from the origin.
**Benefits:** lower latency, reduced origin load, and absorption of traffic spikes and some attacks.

## 14.12 Reverse proxy
A server in front of your backends. It terminates TLS, caches, compresses, routes by path or host, and hides the backend topology.
**Example:** Nginx receives all traffic on port 443 and forwards `/api` to the API service and everything else to the static site.

## 14.13 Forward proxy
A server in front of clients that makes outgoing requests on their behalf. Companies use it to filter, log or cache employee browsing.

## 14.14 VPN
A VPN creates an encrypted tunnel between a device and a network, so traffic appears to come from that network. Used for private access to internal services and for privacy on public Wi-Fi.

## 14.15 Load balancer
Spreads requests across servers and removes unhealthy ones. Layer-4 balancers route by IP and port; layer-7 balancers route by HTTP details such as path or header.

## 14.16 API gateway
A single entry point for clients to many services. It handles authentication, rate limits, routing, request transformation and monitoring, so each service does not repeat that work.

## 14.17 NAT
Network address translation lets many private devices share one public IP address. The NAT device rewrites addresses and ports so replies reach the right device.
**Note:** NAT is why inbound connections to a home device are blocked unless configured.

## 14.18 Firewall
Filters traffic by rules on addresses, ports and protocols. A default-deny policy allows only the traffic each service needs.

## 14.19 REST
REST models the system as resources identified by URLs, manipulated with HTTP methods. Stateless requests, cacheable GETs, and standard status codes.
**Example:** `GET /orders/42`, `POST /orders`, `DELETE /orders/42`.

## 14.20 GraphQL
A query language where the client asks for exactly the fields it needs in one request.
**Benefit:** avoids over-fetching and under-fetching.
**Costs:** caching is harder, and expensive queries need depth and complexity limits.

## 14.21 gRPC
An RPC framework using HTTP/2 and Protocol Buffers, a compact binary format with a strict schema.
**Use when:** service-to-service calls need speed and strong typing.
**Trade-off:** harder to call from a browser and to inspect by hand.

## 14.22 WebSockets
A persistent, two-way connection over one TCP socket, started by an HTTP upgrade request.
**Use when:** both sides must send messages at any time, such as chat or live collaboration.

## 14.23 Server-sent events
A one-way stream from server to client over a plain HTTP connection, with automatic reconnection in the browser.
**Use when:** the server only pushes updates, such as live scores or notifications.

## 14.24 Long polling
The client sends a request that the server holds open until data is ready, then the client immediately asks again.
**Use when:** WebSockets and SSE are unavailable. It costs one request per update and holds open connections.

---

# Part 15 — Detailed notes: APIs, web security and client concerns

## 15.1 Cookies
Small values the server asks the browser to store and send back on each request. Attributes control scope and safety: `HttpOnly` hides them from JavaScript, `Secure` restricts them to HTTPS, and `SameSite` limits cross-site sending.

## 15.2 Sessions
State kept on the server, keyed by an ID that the client holds in a cookie. The server can revoke a session immediately.
**Trade-off:** the session store must be shared across servers, usually in Redis.

## 15.3 JWT
A signed token carrying claims (user ID, roles, expiry). Any service with the key can verify it without a database lookup.
**Trade-off:** tokens cannot be revoked before they expire unless you keep a deny list. Keep them short-lived.

## 15.4 OAuth 2.0
A delegation protocol. A user lets an app access specific resources on another service without sharing the password. The app receives a scoped access token.
**Common flow:** authorization code with PKCE for web and mobile apps.

## 15.5 OIDC
OpenID Connect adds identity on top of OAuth 2.0. It returns an ID token that proves who the user is, which powers "Sign in with Google".

## 15.6 Authentication and authorization
- **Authentication:** who is this? (password, passkey, MFA)
- **Authorization:** what may they do? (roles, permissions, ownership checks)
Check both on every request, and never confuse them.

## 15.7 CORS
Browsers block cross-origin requests unless the server allows them with `Access-Control-Allow-Origin` and related headers. Preflight `OPTIONS` requests check methods and headers before the real request.
**Rule:** allow only the origins you trust. Never reflect any origin with credentials enabled.

## 15.8 CSRF
A malicious site triggers a request to your site, and the browser sends your cookies with it.
**Defenses:** `SameSite` cookies, anti-CSRF tokens, and checking the `Origin` header.

## 15.9 Caching headers
- `Cache-Control` says how long and where a response may be cached.
- `ETag` is a version identifier. The client sends it back, and the server replies `304 Not Modified` if nothing changed.

## 15.10 Compression
Gzip and Brotli shrink text responses. Compress text, not already-compressed images or video.

## 15.11 Rate limiting
Caps how many requests a client may make in a time window. Use token-bucket or sliding-window counters with a shared store, and return `429 Too Many Requests` with a retry hint.

## 15.12 Idempotency
An idempotent request can be repeated safely. GET, PUT and DELETE are idempotent by definition. For POST, clients send an idempotency key so retries do not create duplicates.

## 15.13 Retries
Retry transient failures with exponential backoff and jitter, so many clients do not retry in lockstep. Retry only idempotent operations, or ones protected by an idempotency key.

## 15.14 Circuit breaker
Stops calls to a failing dependency for a period, returning a fast fallback instead. States: closed (normal), open (failing fast), half-open (trial calls to test recovery).

## 15.15 Timeouts
Every network call needs a timeout. Without one, a slow dependency holds threads and connections until the caller collapses.
**Rule:** set timeouts shorter than the caller's own timeout, so failures propagate cleanly.

## 15.16 API versioning and pagination
- **Versioning:** put the version in the path or header, and keep old versions working until clients move.
- **Pagination:** prefer cursor-based paging over offset paging for large, changing datasets, since offsets get slow and skip or repeat rows as data changes.

---

# Part 16 — Detailed notes: security

## 16.1 Encryption
Encryption turns readable data into unreadable data unless you hold the key.
- **In transit:** TLS protects data on the wire.
- **At rest:** disk or database encryption protects stored data.
- **Symmetric** (one shared key, fast) versus **asymmetric** (public and private key pair, used to exchange keys and sign).

## 16.2 Hashing
A hash is a one-way fingerprint of data. Use it to check integrity or to store passwords, never to store reversible secrets.
**Rule for passwords:** use a slow, purpose-built hash such as bcrypt, scrypt or Argon2, not SHA-256 alone.

## 16.3 Salt
A random value added to each password before hashing. Two users with the same password get different hashes, which defeats precomputed lookup tables.

## 16.4 XSS (cross-site scripting)
An attacker gets their script to run in another user's browser, usually because user input is rendered without escaping.
**Defenses:** escape output by context, use frameworks that escape by default, set a strict Content Security Policy, and mark cookies `HttpOnly`.
**Example:** a comment field that stores `<script>` and runs it for everyone who views the page.

## 16.5 CSRF (cross-site request forgery)
A malicious page makes the victim's browser send an authenticated request to your site. See section 15.8 for defenses.

## 16.6 SQL injection
User input is concatenated into a SQL string, so the input changes the query.
**Defense:** always use parameterized queries or prepared statements. Never build SQL by string concatenation.
**Example:** a login field containing `' OR '1'='1` returns every row if the query was built by concatenation.

## 16.7 SSRF (server-side request forgery)
An attacker makes your server fetch a URL they choose, which can reach internal services such as cloud metadata endpoints.
**Defenses:** allowlist destinations, block private address ranges, and disable redirects for fetches.

## 16.8 Clickjacking
A malicious page embeds your site in an invisible frame and tricks the user into clicking it.
**Defenses:** the `X-Frame-Options` header or `frame-ancestors` in Content Security Policy.

## 16.9 Authentication and authorization checks
Verify identity (authentication) and permission (authorization) on every request, on the server. Client-side checks only improve the user experience.
**Common bug: IDOR**, where a user changes an ID in a URL and reads someone else's record. Check ownership on each object access.

## 16.10 API security
- Require authentication and scope tokens narrowly.
- Validate all input against a schema.
- Rate limit and monitor for abuse.
- Return minimal error detail to clients.
- Keep secrets out of code and logs.

## 16.11 OWASP Top 10
A widely used list of the most critical web application risk categories, updated periodically. It covers access control, cryptographic failures, injection, insecure design, misconfiguration, vulnerable components, identification and authentication failures, integrity failures, logging gaps, and server-side request forgery. Use it as a checklist in reviews.

## 16.12 Secrets management
Store credentials in a dedicated vault, not in source code or environment files committed to git. Rotate them, grant each service only the secrets it needs, and audit access.

---

# Part 17 — Detailed notes: observability and reliability

## 17.1 Metrics
Numeric measurements sampled over time: request rate, error rate, latency percentiles, CPU. They are cheap to store and good for alerts and dashboards.
**Tools:** Prometheus collects metrics by scraping endpoints; Grafana draws dashboards from them.

## 17.2 Logs
Timestamped records of discrete events. They explain what happened in detail.
**Practice:** use structured logs (JSON) with a request ID, so one request can be followed across services.
**Stacks:** the ELK stack (Elasticsearch, Logstash, Kibana) or hosted services such as Splunk and Datadog.

## 17.3 Tracing
A trace follows one request across services, recording each step (span) with its timing. It shows where time is spent and where failures start.
**Standard:** OpenTelemetry provides one set of APIs and SDKs that send metrics, logs and traces to any backend.

## 17.4 Health checks
Endpoints that report whether a service can do its job. Liveness checks whether the process should be restarted; readiness checks whether it should receive traffic.

## 17.5 SLI, SLO and SLA
- **SLI (indicator):** the measurement, such as the share of requests answered under 300 ms.
- **SLO (objective):** the target for that measurement, such as 99.9% over 30 days.
- **SLA (agreement):** the contract with customers, with penalties if missed. It is usually looser than the internal SLO.
**Use:** the error budget (the allowed failure share under the SLO) decides whether to ship features or fix reliability.

## 17.6 Feature flags
A switch in code that turns a feature on or off without a deploy. Use them to release gradually, test in production, and roll back fast.
**Hygiene:** remove flags once the feature is fully launched, or the code becomes hard to follow.

## 17.7 Configuration management
Keep configuration (URLs, limits, timeouts) outside the code, versioned, and environment-specific. Change it without rebuilding the application where possible.

## 17.8 Deployment strategies
- **Recreate:** stop the old version, start the new. Simple, with downtime.
- **Rolling update:** replace instances a few at a time. No downtime, but old and new versions run together.
- **Blue-green:** run two identical environments and switch traffic at once. Instant rollback.
- **Canary:** send a small share of traffic to the new version, watch the metrics, then widen the rollout.

## 17.9 Autoscaling
Add or remove instances based on a signal such as CPU, queue depth or request rate. Set minimum and maximum sizes, and scale out faster than you scale in to avoid flapping.

## 17.10 Service discovery
Services find each other through a registry or DNS rather than fixed addresses. The registry tracks healthy instances as they start and stop.

## 17.11 Service mesh and sidecars
A service mesh moves networking concerns (retries, mTLS, tracing, traffic routing) out of application code. A sidecar proxy runs next to each service and handles them.
**Istio** is a widely used mesh; **Envoy** is the proxy it commonly uses.
**Trade-off:** more moving parts and latency; worth it when many services need the same policies.

## 17.12 Central logging and distributed tracing together
Logs, metrics and traces answer different questions. Use metrics to notice a problem, traces to locate it, and logs to explain it.

---

# Part 18 — Detailed notes: cloud platforms and infrastructure

## 18.1 Cloud platforms
AWS, Azure and GCP offer similar building blocks: compute, storage, databases, networking, and managed services. Pick by existing skills, existing contracts, and the managed services each one does best.

## 18.2 Regions and availability zones
- **Region:** a geographic area with several data centres. Choose one near your users and your data's legal location.
- **Availability zone:** an isolated data centre inside a region. Spread instances across zones so one failure does not take you down.

## 18.3 IAM
Identity and access management defines who (users, services) can do what (actions on resources). Grant least privilege, use roles for services rather than long-lived keys, and review permissions regularly.

## 18.4 Virtual machines (EC2 and similar)
A virtual machine is a server you configure and manage. You control the operating system and software, and you pay for the time it runs. Use when you need full control or run software that does not fit a managed service.

## 18.5 Serverless functions (Lambda and similar)
Code runs on demand, billed per request and duration. You manage no servers, and capacity scales automatically.
**Limits:** maximum run time, cold-start latency, and a stateless model.
**Use when:** traffic is spiky, tasks are short, and event triggers drive the work.

## 18.6 Object storage (S3 and similar)
Stores files as objects with keys, in a practically unlimited, durable store. Good for images, backups and data lakes. It is not a file system and is slower for small random updates.

## 18.7 CDN services (CloudFront and similar)
A managed CDN that uses cloud storage or servers as origins, with edge caching, TLS and custom rules.

## 18.8 Containers
A container packages an application with its dependencies so it runs the same everywhere. Docker builds and runs containers.
**Rule:** containers share the host kernel, so they isolate processes but are lighter than virtual machines.

## 18.9 Orchestration: Kubernetes, ECS and EKS
An orchestrator schedules containers across machines, restarts failed ones, scales them, and routes traffic.
- **Kubernetes:** declarative. You describe the desired state (ten replicas, this image) and the controller converges to it.
- **ECS:** AWS's own orchestrator, simpler, tightly integrated with AWS.
- **EKS:** managed Kubernetes on AWS, where AWS runs the control plane.

## 18.10 Autoscaling in the cloud
Scale instances or containers on metrics such as CPU, queue depth, or custom signals. Pair horizontal autoscaling with load balancers, and set limits so a bug cannot create unlimited cost.

## 18.11 Cloud monitoring and logging
Managed services collect metrics and logs from cloud resources and provide dashboards and alerts. Use them for infrastructure signals, and forward application logs and traces to a shared observability platform.

## 18.12 Cloud security
The provider secures the physical and core infrastructure; you secure your configuration, identities, data and code. Common mistakes: public storage buckets, over-broad IAM roles, and secrets in code.

## 18.13 Cloud architecture principles
- Design for failure: assume instances and zones will disappear.
- Automate everything: infrastructure as code, pipelines, and repeatable deployments.
- Prefer managed services when they meet the need, so your team runs less.
- Keep components loosely coupled, so each can scale and fail on its own.

---

# Part 19 — Detailed notes: design patterns

Design patterns are reusable solutions to recurring design problems. Use them to name a design clearly, not to add abstraction for its own sake.

## 19.1 Creational patterns
- **Factory:** a method decides which concrete class to create, so callers depend on an interface. Example: a payment factory returns a card or wallet processor based on the request.
- **Singleton:** one shared instance per process. Use it sparingly; it hides dependencies and complicates testing. Prefer dependency injection.
- **Builder:** constructs a complex object step by step. Example: an HTTP request builder that sets URL, headers and body in a readable chain.
- **Prototype:** creates new objects by copying an existing one, useful when creation is expensive.

## 19.2 Structural patterns
- **Adapter:** converts one interface into another. Example: wrapping a third-party SMS client so the app calls a `Notifier` interface.
- **Facade:** a simple interface over a complicated subsystem. Example: a `checkout()` method that coordinates inventory, payment and shipping.
- **Decorator:** adds behaviour by wrapping an object with another that has the same interface. Example: a logging wrapper around a repository.

## 19.3 Behavioural patterns
- **Strategy:** selects an algorithm at runtime through a shared interface. Example: shipping cost calculated by standard, express or pickup strategy.
- **Observer:** objects subscribe to changes in a subject and are notified. Example: UI components update when a model changes.
- **Command:** wraps a request as an object, so it can be queued, logged, retried or undone.
- **Mediator:** a central object coordinates interactions between peers, so they do not reference each other directly.
- **Chain of responsibility:** a request passes along a chain of handlers until one handles it. Example: middleware in a web framework.
- **State:** an object changes behaviour when its internal state changes. Example: an order that behaves differently in `paid`, `shipped` and `cancelled`.
- **Template method:** a base class defines the steps of an algorithm and subclasses fill in some of them.

## 19.4 Architectural patterns for code structure
- **Repository:** a collection-like interface over data access. Callers ask for objects; the repository hides the database.
- **Dependency injection:** an object receives its collaborators from outside instead of creating them. Makes code testable and swappable.
- **MVC:** model (data and rules), view (presentation), controller (handles input and chooses the view).
- **MVVM:** a view binds to a view-model that exposes observable state, common in desktop and mobile UI frameworks.
- **Clean architecture:** dependencies point inward. Business rules sit in the centre, and frameworks and databases are details at the edge.
- **Hexagonal (ports and adapters):** the core talks through ports; adapters connect them to HTTP, databases, queues. Lets you swap infrastructure without touching the core.

## 19.5 Low-level design habits
- Start from the requirements and the nouns (entities) and verbs (operations).
- Keep classes focused on one responsibility.
- Depend on interfaces at boundaries, not concrete classes.
- Choose a pattern only when it removes a real, current problem.

---

# Part 20 — Detailed notes: architecture basics and consistency

## 20.1 Monolith
A single deployable application that contains all features.
**Benefits:** simple to build, test, deploy and debug; one database transaction covers everything.
**Costs:** one change means redeploying everything, and scaling one feature means scaling the whole app.
**Advice:** start as a well-structured monolith and split only when team size or scaling needs make it worthwhile.

## 20.2 Distributed systems
A set of computers that communicate over a network and appear to users as one system.
**Core difficulties:** partial failure (some parts fail while others run), unreliable networks, unsynchronized clocks, and no shared memory.
**Rule:** assume the network can delay, reorder, duplicate or drop messages.

## 20.3 Maintainability
How easily a system can be understood, changed and operated over time.
**Practices:** clear boundaries between modules, consistent naming, automated tests, documentation of decisions, and removal of dead code.

## 20.4 Performance
How quickly the system responds under a given load.
**Measure first:** track latency percentiles and profile before optimizing. Most slow systems are slow in one or two places, such as a query or an external call.

## 20.5 Bandwidth
The maximum data a link can carry per second. Bandwidth limits the volume of data, while latency limits how quickly a single message arrives.
**Example:** a large file upload is bandwidth-bound; a small API call is latency-bound.

## 20.6 Fault tolerance
The ability to keep working when some components fail.
**Techniques:** redundancy, replication, timeouts, retries with backoff, circuit breakers, and graceful degradation (serve cached or reduced data rather than an error).

## 20.7 Strong and eventual consistency
- **Strong consistency:** after a write completes, every read returns that value. Simple to reason about; costs latency and availability.
- **Eventual consistency:** replicas converge if writes stop. Reads may be stale for a while; faster and more available.
**Example:** a bank balance needs strong consistency; a follower count can be eventually consistent.

## 20.8 Consistency models in general
Between strong and eventual there are useful middle grounds:
- **Read-your-writes:** a user always sees their own recent writes.
- **Monotonic reads:** a user never sees data go backwards in time.
- **Causal consistency:** causally related operations are seen in order.

## 20.9 PACELC
An extension of CAP. If there is a partition (P), choose availability (A) or consistency (C). Else (E), when the network is healthy, choose latency (L) or consistency (C).
**Why it helps:** most of the time there is no partition, so the latency-versus-consistency choice affects everyday performance.
**Example:** a system that replicates asynchronously gets low latency at the cost of possibly stale reads, even when nothing is broken.

## 20.10 Trade-offs in practice
Every design decision trades one quality for another. Write the trade-off down: what you gain, what you give up, and what would make you change your mind.

---

# Part 21 — Detailed notes: architecture styles, cache layers and logging

## 21.1 Client-server architecture
Clients send requests and servers send responses. Most web and mobile apps follow this model: the browser or app is the client, and a backend exposes an API.
**Strengths:** clear responsibilities and central control of data.
**Weakness:** the server can become a bottleneck or a single point of failure, which is why load balancers and replicas exist.

## 21.2 Microservices architecture
The system is split into small services, each owning one business capability and its data, deployed independently.
**Benefits:** teams can work and deploy independently, and each service scales on its own.
**Costs:** network calls can fail, data is spread across services (so joins become API calls or events), and you need tracing, monitoring and automated deployment.
**Rule:** split along business boundaries, not technical layers, and only when the monolith's pain is real.

## 21.3 Serverless architecture
Business logic runs as functions triggered by events, while the cloud provider runs and scales the servers.
**Benefits:** no server management, pay for execution, and automatic scaling.
**Costs:** cold starts, time and memory limits, vendor-specific services, and harder local testing.
**Example:** an image upload triggers a function that creates thumbnails and writes them to object storage.

## 21.4 Event-driven architecture
Services publish facts (an order was placed), and others subscribe and react. Producers do not know who consumes the events.
**Benefits:** loose coupling and easy addition of new consumers.
**Costs:** eventual consistency, duplicate and out-of-order events, and debugging across asynchronous flows.

## 21.5 Peer-to-peer architecture
Every node acts as both client and server. There is no central server, and nodes find each other through a discovery mechanism.
**Benefits:** no single point of failure, and capacity grows with the number of peers.
**Costs:** discovery, trust and data availability are harder; a peer may leave at any time.
**Example:** file sharing, where downloads come from many peers holding pieces of the file.

## 21.6 Browser cache
The browser stores responses and reuses them while they are fresh, controlled by `Cache-Control` and validated with `ETag` (see section 15.9).
**Use:** static assets such as images, scripts and styles. Long cache lifetimes with versioned file names give the best results.

## 21.7 Application cache
A cache inside a single process, such as an in-memory map or a memoized function.
**Benefit:** the fastest possible lookup, with no network hop.
**Limit:** each instance has its own copy, so data can differ between servers, and it is lost on restart. Use it for data that is small and safe to duplicate.

## 21.8 Database cache
The database keeps frequently used pages and query results in its own memory (its buffer pool).
**Benefit:** repeated reads are fast without any application changes.
**Limit:** the cache is inside the database, so it does not reduce the number of connections or the load on writes.

## 21.9 Distributed cache
A shared cache cluster, such as Redis or Memcached, used by many application servers.
**Benefit:** every server sees the same cached data, and the cache can be scaled separately.
**Costs:** a network hop per lookup, and a new failure point that needs replication or fallback to the database.

## 21.10 Central logging
Every service sends its logs to one shared store, where they can be searched and correlated.
**Practice:** use structured logs with a request or trace ID, and forward them with an agent. Set retention and access rules, and avoid logging secrets or personal data.
**Tools:** the ELK stack, Splunk, Datadog, or cloud logging services.
