#  Starting prompt
We are making a MacOS Python program that allows users to control their desktop with their hands.

References:
Attached is an article showing an EXAMPLE and IS MERELY AN EXAMPLE on how the tracking can be done in python. Reason your options and use the best one. You may choose to find other examples on python finger tracking programs for your reference and git clone them to refer.

Key features:
- Tracking fingers and gestures (test mode to see the tracking)
- Three fingers (thumb, index, middle) moves the mouse (with the index being the main point of control)
- Curl index and middle fingers to left click, thumb to right click
- Pinch all three fingers to drag a window (no matter where the cursor is)

First, create the base template (tracking of fingers and curling, making sure that the program does not track anything else)
Test your program, do not stop until you get the tracking accurate and SMOOTH. Keep reasoning if you have to.
Then, work on another file which controls the main loop.
You may want to split your work neatly into separate files and follow good coding practices and standards.
Read through this prompt and your own implementation plan thoroughly over and over again to not miss-do anything.

#  Improvements made
- Made sure tracking of gestures, except pausing, was intentional by checking if the ring and pinky fingers were curled.
- Changed pinch detection to consider only distance from thumb to index tips because I found that this distance is the most reliable.
- Added a pause feature that pauses the program when the user opens their hand (all 5 fingers up). This is to prevent accidental mouse movements when the user is not using the program.
- Changed the thumb curling detection because the thumb curls differently from the other fingers.

#  Next steps
- Scroll wheel functionality
    - Move up, maybe with left hand
- Resizing of windows
    - Open fingers
    - Pinch
    - Maybe with left hand
- Open Mission Control
    - Open both hands
- Closing of browser tabs
    - Swipe away
