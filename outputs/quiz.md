1. Which of the following is a primary objective of the Singleton pattern in software design?  
A. To allow multiple instances of a class to be created dynamically  
B. To ensure only one instance of a class exists in a system  
C. To enable inheritance from multiple parent classes  
D. To reduce the number of methods in a class  

B — The research states: "Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe." [S1]  

2. What is the main purpose of providing a global access point in a Singleton pattern?  
A. To allow users to create new instances without restrictions  
B. To render the instance accessible in a centralized manner  
C. To hide the implementation details of the class  
D. To increase the complexity of object creation  

B — The research states: "Fournir un point d’accès global : rendre l’instance accessible de manière centralisée." [S1]  

3. Which of the following is a direct benefit of using the Singleton pattern in memory management?  
A. It increases the number of objects created in the system  
B. It avoids unnecessary duplication of expensive objects  
C. It allows for parallel execution of all instances  
D. It reduces the need for object initialization  

B — The research states: "Réduire la consommation mémoire : éviter la duplication inutile d’objets coûteux." [S1]  

4. What does the principle of "encapsuler ce qui varie" mean in software design?  
A. To combine stable and variable components into one class  
B. To isolate what changes from what remains stable  
C. To remove all variables from the system  
D. To ensure all components are updated simultaneously  

B — The research states: "Isoler ce qui change de ce qui reste stable." [S2]  

5. In data science systems, which of the following components is considered stable?  
A. The method of preprocessing  
B. The metric used for evaluation  
C. The pipeline global (split, train, evaluate)  
D. The model architecture  

C — The research states: "ce qui est stable : le pipeline global (split, train, evaluate)." [S2]  

6. Which of the following components is identified as varying frequently in a data science pipeline?  
A. The overall pipeline structure  
B. The data split strategy  
C. The model, the metric, the method of pre-treatment  
D. The evaluation environment  

C — The research states: "ce qui varie le plus souvent : le modèle, la métrique, la méthode de prétraitement." [S2]  

7. What design tools are used to manage variable components in a system according to the research?  
A. Only inheritance  
B. Only abstraction  
C. Abstraction, inheritance, or composition  
D. Only composition  

C — The research states: "On utilise l’abstraction, héritage, ou composition pour gérer ça." [S2]  

8. What is the main benefit of encapsulating variable components in a data science system?  
A. It increases the speed of data processing  
B. It makes the system more extensible and maintainable  
C. It reduces the need for testing  
D. It eliminates the need for pipelines  

B — The research states: "En encapsulant les parties variables dans des classes/stratégies, on rend le système extensible et maintenable." [S2]  

9. How does the Singleton pattern contribute to system consistency?  
A. By allowing multiple instances to share different data  
B. By ensuring all parts of the system use the same state  
C. By increasing the number of available objects  
D. By removing all shared variables  

B — The research states: "Assurer la cohérence : partager le même état dans tout le système." [S1]  

10. Which of the following statements is directly supported by the research regarding the use of Singleton?  
A. It should be applied to every class in a system  
B. It ensures only one instance exists and provides centralized access  
C. It eliminates the need for abstraction  
D. It allows for dynamic object creation without constraints  

B — The research states: "Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe. Fournir un point d’accès global : rendre l’instance accessible de manière centralisée." [S1]  

## Answer Key  
1. B — The research states: "Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe." [S1]  
2. B — The research states: "Fournir un point d’accès global : rendre l’instance accessible de manière centralisée." [S1]  
3. B — The research states: "Réduire la consommation mémoire : éviter la duplication inutile d’objets coûteux." [S1]  
4. B — The research states: "Isoler ce qui change de ce qui reste stable." [S2]  
5. C — The research states: "ce qui est stable : le pipeline global (split, train, evaluate)." [S2]  
6. C — The research states: "ce qui varie le plus souvent : le modèle, la métrique, la méthode de prétraitement." [S2]  
7. C — The research states: "On utilise l’abstraction, héritage, ou composition pour gérer ça." [S2]  
8. B — The research states: "En encapsulant les parties variables dans des classes/stratégies, on rend le système extensible et maintenable." [S2]  
9. B — The research states: "Assurer la cohérence : partager le même état dans tout le système." [S1]  
10. B — The research states: "Contrôler l’unicité : empêcher la création de plusieurs instances d’une même classe. Fournir un point d’accès global : rendre l’instance accessible de manière centralisée." [S1]
