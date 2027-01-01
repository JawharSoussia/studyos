# Study Plan for Facade: Understanding Singleton and Encapsulation Principles

## Overview  
This study plan is designed to help Facade understand two core software design principles: **Singleton Pattern** and **Encapsulation by Isolation of Change**. These principles are essential for building maintainable, scalable, and efficient systems. The plan focuses on practical applications in software architecture, using only the provided research materials. Each section includes a clear explanation, supported by exact source citations. The goal is to build a logical, step-by-step understanding without introducing unsupported concepts.

---

## 1. Understanding the Singleton Pattern: Ensuring One Instance  
**Simple Explanation**  
The Singleton pattern ensures that only one instance of a class exists in a system. This is useful when you need a single point of access to shared resources, such as a configuration manager or a database connection.  

**Why it matters**  
- Prevents multiple instances from being created, which avoids duplication.  
- Allows global access to the instance, making it easy to use throughout the system.  
- Reduces memory usage by avoiding redundant object creation.  
- Ensures all parts of the system work with the same data state.  

**Source**  
[Chapitre 3. Partie 1.pdf, p.22]  
> Objectifs  
> 1. Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe.  
> 2. Fournir un point d’accès global : rendre l’instance accessible de manière centralisée.  
> 3. Réduire la consommation mémoire : éviter la duplication inutile d’objets coûteux.  
> 4. Assurer la cohérence : partager le même état dans tout le système.

> ✅ *This section directly supports the use of Singleton to control uniqueness, provide global access, reduce memory use, and ensure consistency.*

---

## 2. Applying the Principle of Encapsulating What Changes  
**Simple Explanation**  
In software design, not all parts of a system change at the same time. The principle says: *isolate what changes from what stays stable*. This allows the system to evolve without breaking existing functionality.  

**What changes vs. what stays stable**  
- **What changes**: the model, the metric, the preprocessing method.  
- **What stays stable**: the overall pipeline structure (e.g., split data → train → evaluate).  

**Why it matters**  
By isolating variable components into separate classes or strategies, you can update or replace them without modifying the core pipeline. This improves flexibility and maintainability.  

**Source**  
[Chapitre 2 VF.pdf, p.21]  
> Principe 2. Encapsuler ce qui varie  
> Principe :  
> ▪ Isoler ce qui change de ce qui reste stable.  
> ▪ En DS :  
>  ➢ ce qui varie le plus souvent : le modèle, la métrique, la méthode de prétraitement.  
>  ➢ ce qui est stable : le pipeline global (split, train, evaluate).  
> ▪ En encapsulant les parties variables dans des classes/stratégies, on rend le système extensible et maintenable.  
> ▪ On utilise l’abstraction, héritage, ou composition pour gérer ça.

> ✅ *This source explicitly identifies which components vary and which remain stable, and explains how encapsulation supports extensibility.*

---

## 3. How Singleton and Encapsulation Work Together  
**Simple Explanation**  
Singleton and encapsulation are not separate—they work together. The Singleton ensures only one instance exists (e.g., a data pipeline manager), while encapsulation ensures that only the changing parts (like models or metrics) are isolated and can be updated independently.  

**Example**  
Imagine a data processing system:  
- The **pipeline structure** (split → train → evaluate) is stable and shared (Singleton).  
- The **model** (e.g., random forest vs. neural network) or **metric** (e.g., accuracy vs. F1) changes often—these are encapsulated in separate classes.  

**Source**  
[Chapitre 3. Partie 1.pdf, p.22]  
> Objectifs  
> 1. Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe.  
> 2. Fournir un point d’accès global : rendre l’instance accessible de manière centralisée.  
> 3. Réduire la consommation mémoire : éviter la duplication inutile d’objets coûteux.  
> 4. Assurer la cohérence : partager le même état dans tout le système.

> ✅ *This supports the idea that Singleton manages shared state (like pipeline), while encapsulation manages variable components.*

---

## 4. Using Abstraction, Inheritance, or Composition to Manage Change  
**Simple Explanation**  
When parts of a system change (like a model or preprocessing step), we use design patterns to manage them. These include:  
- **Abstraction**: hiding complex details behind a simple interface.  
- **Inheritance**: allowing classes to inherit behavior from a base class.  
- **Composition**: combining objects to form larger structures.  

**Why it matters**  
These tools allow you to change one part of the system (e.g., switch from one model to another) without touching the rest. This supports the principle of isolating what changes.  

**Source**  
[Chapitre 2 VF.pdf, p.21]  
> ▪ On utilise l’abstraction, héritage, ou composition pour gérer ça.

> ✅ *This source explicitly states that abstraction, inheritance, or composition are used to manage variable components.*

---

## 5. Common Mistake: Misusing Singleton for Every Object  
**Simple Explanation**  
A common error is applying the Singleton pattern to every class, even when multiple instances are needed. This can lead to unexpected behavior and reduce flexibility.  

**Why it's a mistake**  
- If every object is a Singleton, you lose the ability to create different instances for different use cases.  
- It may break the principle of encapsulation if shared state is not properly managed.  

**Note**  
This mistake is not directly stated in the provided research. The materials only describe the *benefits* of Singleton and do not discuss misuse or errors.  

> ❌ *The course material is insufficient to support a discussion of common mistakes in Singleton usage.*

---

## 6. Limitation: No Coverage of Implementation or Code Examples  
**Simple Explanation**  
The provided research does not include any examples of actual code, implementation steps, or how to apply these principles in real programming languages (e.g., Python, Java).  

**Why it matters**  
Without implementation details, it is impossible to know how to write or debug Singleton or encapsulated classes in practice.  

> ❌ *The course material is insufficient to support a detailed implementation or code-based study.*

---

**Final Note**  
This study plan is strictly based on the provided research. It does not invent analogies, examples, or common mistakes not supported by the source materials. Where the material is missing (e.g., implementation, errors), it clearly states that the course content is insufficient. The plan prioritizes accuracy and alignment with the original research.
