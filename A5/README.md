# A5 – Project Reflection



**Group:** ARCH06  

**Focus area:** Architecture  

**Group members:** Albert Manzanares Fernández, Yarne Lambrechts, Yasmin Ayad Hussein Al-Seelawi



---



## 1. Individual Reflections



### 1.1 Albert – Individual Reflection


Coming from Advanced Building Design, I was used to working with BIM and IFC mainly to model and view buildings. I had barely used Python. During this course, I started to see an IFC model as a source of data I could use to answer design questions.

A4 is where that clicked for me. Our tool read an IFC model, estimated room occupancy, and flagged corridors for review. I was surprised when it found a section of the ground-floor corridor that measured 1.20 m against our 1.30 m screening reference. That 10 cm difference gave us a specific place to look at more closely on the plan. I’d like to explore whether the same approach could help us identify narrow door openings along an escape route.

The hardest part of the course was understanding what the assignments expected. I often felt lost about where to start or how much detail to include. Seeing an example of a finished submission early on would have helped me judge whether I was on the right track.

In our group, we divided the work and reviewed each other’s parts. I worked on organising the A4 functions and matching their outputs to the blocks in our node-comply diagram. Putting the tool together helped me understand how much the result depended on connecting different pieces of information. An estimate of how many people are in a room only helps us assess a corridor once we know whether that room feeds into it. That’s what I’d like to take forward from the course: using the information in a BIM model to make better-informed design decisions




### 1.2 Yarne – Individual Reflection
Before this course, I had only taken one course in my bachelor where I used Python, so my programming knowledge was limited. I had almost never heard of BIM or IFC, and I would have placed myself at the level of a modeller. My expectation was to learn how a model can contain information, which types of information are present, and how we can use that information.

During the course, I learned the basics of OpenBIM, IFC and IfcOpenShell. I now understand what they are and what possibilities and limitations they have. By the end, I would describe my level as a BIM self-learner. My understanding of Python has also grown, especially in a building-related context, where before my knowledge was fairly general. I can now read, adjust and write code myself, although I still prefer to have some help and enough time. This is also what I still need to work on: writing code more independently.

In the beginning, it was difficult to follow the lectures because I had no prior knowledge of BIM. After a while, this became easier. A4 was the most educational assignment for me. We created a complete tool, and it was satisfying to see it work. The structure of the code behind it was also complex and interesting, so it was very useful to work through it. We definitely used AI during the course. Tools that can help with troubleshooting or give a starting point for the code are very handy. However, I always tried to understand the code afterwards, so I was not just copying it.

I think the freedom in choosing our own use cases was good, and I would not have preferred fewer options. With enough discipline, this works well. The number of tools in the course was sometimes too much, and it was hard to understand all of them properly. The guidance from the TAs was good and sometimes needed, because there was quite often some confusion.

Our group worked well together. We took turns doing the tasks and corrected or added to each other's work. Everyone did their tasks very well, so I would not change much.

Looking ahead, I do not have a specific idea for my thesis yet. I expect it will be related to structures and sustainability, and I think BIM could potentially play a role in that. In my future career, I expect to come across OpenBIM mainly for exchanging data between different parties, because it allows information to be shared without depending on one specific software. I do not know if I will do much coding myself, but I will definitely take the knowledge from this course with me, especially the understanding of building models.

Overall, the journey from A1 to A5 took me from a modeller with almost no knowledge of BIM data, just modelling, to a BIM self-learner who understands how building models hold information and how this information can be used.





### 1.3 Yasmin – Individual Reflection



Before starting this course, I already had a good understanding of BIM, particularly modelling and design using software such as Revit. However, I had limited experience with using programming to analyse information from BIM models.



I had previously taken two courses involving Python, but programming has always been challenging for me, and I often relied on AI without fully understanding the code. During this course, I feel that my understanding has improved significantly. I am still not confident in programming independently, but I now understand much better what the code does. I believe this is partly because we worked with building-related problems and IFC models that I was already familiar with from a previous course. I still need more practice to become confident in programming without assistance.



One of my biggest challenges was understanding what was expected in the assignments. Even after completing them, I sometimes questioned whether our solutions were sufficient or too simple. Although the course provided examples and resources, I sometimes struggled to judge the expected level of complexity. However, I appreciated the freedom to choose our own use cases and develop our own ideas.



I found Tim's teaching style different from traditional lectures at DTU. At times, the activities felt a little chaotic, especially when I could not immediately see how they related to the assignments. However, I genuinely enjoyed the informal and relaxed atmosphere, which made the classes more engaging and enjoyable.



I also had a very positive experience with my group. Initially, I was unsure whether we would have similar ambitions, but we collaborated well, divided responsibilities and met our deadlines. I realised that I work best when I have time to understand and complete tasks independently, which sometimes made spontaneous group activities challenging for me.



During A3, I found it interesting to see the different topics other architecture groups chose for their tutorials and how differently the same assignment could be approached.



Looking ahead, I am primarily interested in BIM modelling and design rather than programming. I do not currently expect Python to be a major part of my thesis or future career. However, the course has shown me how BIM information can be used beyond 3D modelling, and I believe this understanding will be valuable in my professional life.



Overall, progressing from A1 to A5 has given me a better understanding of OpenBIM, IFC and how programming can support building analysis. Although I still have much to learn, I feel that I have made meaningful progress.



---



## 2. Group Reflection



### 2.1 Feedback on Our A3 Tutorial



For A3, we developed a tutorial demonstrating how Python and IfcOpenShell could be used to check door information in an IFC model.



The feedback we received was generally positive. The other students found the tutorial well structured and easy to follow, particularly the step-by-step explanations and the Excel report.



They suggested adding more screenshots and visual examples to make the tutorial easier for beginners, as well as explaining the difference between PASS, FAIL and REVIEW more clearly.



Since the submission deadline had already passed when we received the feedback, we did not revise the tutorial. However, the feedback highlighted the importance of clear explanations and visual guidance when communicating technical information.



### 2.2 Did Our A4 Tool Address the A2 Use Case?



In A2, our aim was to develop an IFC-based tool to investigate whether the corridors in Building 2608 had sufficient capacity for the expected number of occupants.



We believe that our A4 tool successfully addressed a large part of this use case. It identified corridors, measured their widths, estimated occupant loads and compared the results with selected BR18 references. The results were presented in Excel and JSON reports.



However, the tool also has limitations. Some rooms lacked sufficient information to estimate occupancy, and certain door connections and corridor measurements still require manual verification.



The project demonstrated how automated BIM analysis can support design decisions, but also how dependent the results are on the quality of the IFC data.



Therefore, we consider the tool useful for identifying potential issues rather than providing a complete flow capacity assessment.



### 2.3 Application in Advanced Building Design



We believe that the tool is most relevant during Stage C – Developed Design, when the building layout is being developed and potential corridor-capacity issues can still influence design decisions.



By identifying possible problems early, designers can review corridor dimensions and expected occupant loads before the design is finalised.



Overall, the process from A2 to A4 helped us understand how a BIM use case can be developed into a working analysis tool, while also showing the importance of reliable model information and professional judgement.



---



## 3. Project References



- [A2 – Use Case](https://github.com/YarneLam/ARC_26_06/tree/main/A2)

- [A3 – Tutorial](https://github.com/YarneLam/ARC_26_06/tree/main/A3)

- [A4 – Corridor Capacity Tool](https://github.com/YarneLam/ARC_26_06/tree/main/A4)

