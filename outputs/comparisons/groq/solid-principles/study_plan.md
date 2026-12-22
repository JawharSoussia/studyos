## Study Plan – SOLID Principles  

**Overview**  
The SOLID set groups five object‑oriented design guidelines introduced by Robert C. Martin. They are intended to help developers write code that is easier to understand, extend, and maintain.  

| Principle | Acronym | Core Idea (as given in the material) |
|-----------|---------|---------------------------------------|
| Single Responsibility Principle | **SRP** | A class should have only one reason to change. |
| Open/Closed Principle | **OCP** | Software entities should be open for extension but closed for modification. |
| Liskov Substitution Principle | **LSP** | Subtypes must be substitutable for their base types. |
| Interface Segregation Principle | **ISP** | Clients should not be forced to depend on interfaces they do not use. |
| Dependency Inversion Principle | **DIP** | High‑level modules should not depend on low‑level modules; both should depend on abstractions.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

---

### 1. Single Responsibility Principle (SRP)  
- **Goal:** Keep each class focused on a single responsibility so that changes affect only one place.  
- **Study actions:** Identify responsibilities in existing classes, refactor to separate concerns.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

### 2. Open/Closed Principle (OCP)  
- **Goal:** Design modules that can be extended (e.g., by subclassing or composition) without altering existing code.  
- **Study actions:** Practice adding new features by creating new classes rather than editing old ones.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

### 3. Liskov Substitution Principle (LSP)  
- **Goal:** Ensure that objects of a subclass can replace objects of the parent class without affecting program correctness.  
- **Study actions:** Write unit tests that use base‑type references and verify subclass behavior matches expectations.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

### 4. Interface Segregation Principle (ISP)  
- **Goal:** Provide clients with narrow, specific interfaces rather than one large, “fat” interface.  
- **Study actions:** Split large interfaces into smaller, role‑focused ones and refactor implementations accordingly.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

### 5. Dependency Inversion Principle (DIP)  
- **Goal:** Depend on abstractions (e.g., interfaces or abstract classes) rather than concrete implementations.  
- **Study actions:** Introduce abstraction layers and use dependency injection to supply concrete services.  

*Source: [S1] Chapitre 1 Introduction DP.pdf, p.13*  

---

### How to Use This Plan  

1. **Read the overview** to memorize the five acronyms and their high‑level intent.  
2. **Study each principle** in order, applying the suggested actions to a small sample project (e.g., a library management system).  
3. **Reflect after each step**: ask yourself whether the code now follows the principle and note any difficulties.  
4. **Iterate**: revisit earlier principles after gaining experience with later ones, as they often reinforce each other.  

> **Note:** The provided material only lists the names and brief descriptions of the SOLID principles. Detailed examples, common pitfalls, or deeper explanations are not included in the source, so this plan focuses on the core ideas that are explicitly mentioned.
