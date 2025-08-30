## Weekly Individual Project Update Report
### Group number: L1-G5
### Student name: Karran Dhillon (Captain)
### Week: 7 (Feb 14th - Feb 27th)
___
1. **How many hours did you spend on the project this week? (0-10)**

   7 hours

2. **Give rough breakdown of hours spent on 1-3 of the following:***
   (meetings, information gathering, design, research, brainstorming, evaluating options, prototyping options, writing/documenting, refactoring, testing, software implementation, hardware implementation)
   1. Meeting to discuss End2End Communication and Detailed Design, 2 hours
   2. Developing the Detailed Design Document, 3 hours
   3. Starting to prototype the Lazy Susan code, 2 hours
 
3. ***What did you accomplish this week?*** _(Be specific)_
  - Started coding the lazy susan; added the object oriented functions and basic functionality the servo must do based on the input messages.
	  - Preliminary code to turn servo added. TBT (To Be Tested) when the servo arrives
- Finalized the communication and sequence of messages our system must receive to perform the Lego analysis (discussed in meeting)
	- Instead of reinventing the wheel, will use gRPC (Remote Procedure Call) on a local server to faciliate message transfer between the systems
	- Finalized what messages each system expects and the order of events for sorting a single piece.
	
4. ***How do you feel about your progress?*** _(brief, free-form reflection)_
As I continue to reiterate, we are hitting our goals. With the detailed design draft due Monday, we are making great progress and hope to finish most of it ahead of the draft deadline; this means we can focus on coding such that not much needs to change from the draft to final submission. End2End has started and we have a plan sorted out.

5. ***What are you planning to do next week***? _(give specific goals)_
- Finish the detailed design draft
- Give feedback to other team and reflect on feedback
- Get a fully functioning End2End Communication between subsystems
- Finish the detailed design final submission

6. ***Is anything blocking you that you need from others?*** _(What do you need from whom)_
Pending John to implement gRPC messaging system, each of us can start testing End2End communication!

