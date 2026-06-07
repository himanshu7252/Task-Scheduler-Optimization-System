# Interview Preparation

## 1. Explain your project.
I built a Task Scheduler Optimization System that takes tasks with priority, deadline, execution time, and profit/importance score, then orders them using sorting, a priority queue, and a greedy optimization strategy. The system compares a naive schedule with an optimized schedule, generates a timeline, finds missed deadlines, and exports reports in CSV and text format.

## 2. Which DSA concepts did you use?
I used arrays/lists to store tasks, sorting to arrange them by deadline or priority, a heap-based priority queue to choose which tasks to keep, and a greedy algorithm to maximize completed work and total profit.

## 3. Why did you use a heap?
A heap gives efficient access to the best or worst task depending on the metric. In this project, it helps remove the least valuable task quickly when the current schedule becomes infeasible.

## 4. What problem does the project solve?
It solves the problem of deciding which tasks should run first when time is limited and deadlines matter. The goal is to complete the most valuable tasks with the fewest deadline misses.

## 5. What is the difference between naive and optimized scheduling?
The naive schedule follows priority first and can miss deadlines more often. The optimized schedule sorts by deadline and uses a heap-based greedy strategy to keep a more valuable feasible set of tasks.

## 6. How does this relate to operating systems?
Operating systems use similar ideas when scheduling CPU processes. They care about priority, fairness, deadlines, and efficient use of CPU time.

## 7. What would you improve next?
I would add a dynamic programming mode for exact optimization on small inputs, a graphical dashboard, and support for CSV and interactive user entry.

## 8. Why is scheduling important in real systems?
Scheduling affects response time, throughput, resource utilization, and user experience. It matters in cloud systems, job queues, project management tools, and operating systems.

## 9. What was the hardest part?
The hardest part was balancing clarity for a student project with a realistic optimization approach. I solved that by keeping the algorithm modular and by showing both naive and optimized results.

## 10. Why is this a good GitHub project?
It is good for GitHub because it has source code, sample data, generated outputs, documentation, and a repeatable demo flow. It shows both problem solving and software packaging skills.
