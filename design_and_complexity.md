# Design & Complexity (Student Write-Up)



DFS is a searching algorithm called Depth-First Search, where the program searches the structure using recursion as far as possible until it hits a dead end; only then does it go back and choose another route. This kind of algorithm is good at traversing tree-like structures. Iteration, or looping, is a more common method of traversing a structure. It is best suited for linear structures, and its benefit is that it doesn't use recursion and thus avoids stack overflow. This program implemented iteration over DFS because the data is transformed into a flat structure (a list), which does not require deep recursion.


The find_item_by_sku operation uses binary search on a sorted list of SKUs efficiently. The program first sorts the list of items by their SKU; this operation costs O(n log n). Then, the binary search algorithm searches through the list of sorted items by consistently dividing the sample size in half, making the worst-case scenario take O(log n) time. This improves the efficiency of the code from linear O(n) to logarithmic O(log n).

Decorators are a way to modify the behavior of functions without changing their core logic. In this project, the decorators logged_query and validate_predicate are implemented. Their core benefits are, first, the separation of tasks, making the function cleaner; they can also be reused. The logged_query decorator tracks and reports the number of items yielded by a generator, while validate_predicate ensures predicate functions return valid boolean results, throwing descriptive errors otherwise.