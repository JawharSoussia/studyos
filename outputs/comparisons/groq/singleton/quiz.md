**Singleton Design Pattern – Quiz**

1. According to the definition, a Singleton guarantees that a class has __________.  
   A. multiple instances with different states  
   B. exactly one instance in the whole system  
   C. at least two instances for redundancy  
   D. no instances until requested  

2. One of the core objectives of a Singleton is to __________.  
   A. increase memory usage by duplicating objects  
   B. provide a global access point to the instance  
   C. hide the instance from all parts of the system  
   D. allow each module to create its own copy  

3. In the Python example, the class variable that stores the unique object is named __________.  
   A. `instance`  
   B. `_instance`  
   C. `singleton`  
   D. `unique_obj`  

4. The `__new__` method creates the Singleton object only when __________.  
   A. `cls._instance` already holds an object  
   B. `cls._instance` is `None`  
   C. the constructor receives a special flag  
   D. the class is subclassed  

5. The guard inside `__init__` (`if not hasattr(self, 'value')`) is used to __________.  
   A. allow the value to be changed on every call  
   B. prevent re‑initialisation of the instance’s state  
   C. delete the attribute `value` after use  
   D. raise an exception if `value` already exists  

6. After executing the test code `a = Singleton(10); b = Singleton(20)`, the expression `a is b` evaluates to __________.  
   A. `False` because two objects were created  
   B. `True` because both names refer to the same object  
   C. `None` because the objects are incomparable  
   D. It raises a TypeError  

7. Which of the following is **not** listed as an objective of the Singleton pattern in the study material?  
   A. Reduce memory consumption  
   B. Ensure consistency of state  
   C. Provide multiple access points  
   D. Control uniqueness of the class  

8. The study notes describe the Singleton as especially useful for __________.  
   A. resources that must be shared across the system  
   B. objects that should never be accessed globally  
   C. temporary data that changes frequently  
   D. independent modules that require isolation  

9. According to the material, what would happen to `a.value` after the second construction `b = Singleton(20)`?  
   A. It becomes `20` because the second call overwrites the value  
   B. It remains `10` because `__init__` is protected from re‑initialisation  
   C. It becomes `None` because the instance is reset  
   D. It raises an AttributeError  

10. Which statement correctly describes the role of the class‑level variable `_instance`?  
    A. It stores a separate instance for each thread.  
    B. It holds the sole Singleton object so that all calls share it.  
    C. It is re‑created on every call to `__new__`.  
    D. It is only used for debugging purposes.  

---

## Answer Key

1. **B** — The definition states the Singleton “guarantees qu’une classe ne possède qu’une seule instance dans tout le système” [S1].  
2. **B** — One of the listed objectives is “Fournir un point d’accès global” [S3].  
3. **B** — The implementation example declares `_instance = None` as the class variable [S2].  
4. **B** — `__new__` creates the object only when `cls._instance is None` [S2].  
5. **B** — The guard `if not hasattr(self, 'value')` protects against re‑initialisation [S2].  
6. **B** – The test code prints `True` for `a is b`, confirming both refer to the same instance [S2].  
7. **C** – “Provide multiple access points” is not among the four objectives; the objectives are control uniqueness, global access point, reduce memory, ensure consistency [S3].  
8. **A** – The definition notes the pattern is “Très utile pour les ressources partagées” [S1].  
9. **B** – After the second construction, `a.value` remains `10` because `__init__` does not overwrite the value [S2].  
10. **B** – `_instance` “stores the created object… all calls share it” as described in the implementation explanation [S2].
