# Overview of Project

I recently had great success using Chat-GPT to generate a series of HIIT-style exercise plans for me.

Here is the prompt I used:

"I want to build a set of sort of hit exercises or weight sessions. I’m gonna be doing it three times a week for 45 minutes. I want good rest in there. I want to focus on upper body core and legs in a ratio of 3 to 2 to one so you know cause most of my leg work is gonna be done by running but the upper body so shoulders chest arms I really wanna get those booted up cause is important. Legs are important but you know not as much so please suggest a set of exercises that I can do with a hit style so it might be a minute on 30 seconds off minute on 30 seconds off sort of thing please it’s gonna take 45 minutes. I’m gonna do it three times a week"

It provided some good information back, but I refined it:

 " that’s pretty good but I don’t have any equipment apart from some 10 kg dumbbells and 20 kg kettlebell. I don’t have a bench. It's literally just me in a room so if you could suggest exercises that can accommodate this in line with the scheme presented earlier please"

I then asked it to put it into a concise tabulated form.

However then I need it programming into an app on my phone that I use (Interval Timer) - but this was going to take ages, as there were 3 blocks of exercises, each block containing 3 distinct movements, and this is all repeated 3x across the week! No good.

I want to build a program that can interpret a NEW set of instructions, and build a functional HIIT timer, with named exercises, timings, count downs... all that.

Initially it'll be built in Python (can just run as an app perhaps using Tkinter or similar) - but ultimately this will be an iOS app.

A good MVP could be:
Voice input.
LLM generates structured workout.
User reviews/edit exercises.
Start timer.
Audio cues: “Next: push-ups. Three, two, one…”
Save favourite workouts.