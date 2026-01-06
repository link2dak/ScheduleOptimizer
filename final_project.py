import sys
sys.path.append('aima-python')
from search import *
import math
import random
import time

"""
State Representation: 
    A double array of Class object, the first array is 
    of length 5 that represent the 5 days in a week. 
    The second array is the time table and will have 
    exactly 12 slots that represent the 10 1 hour from 
    8am-9pm during the school day.
    [[Monday], [Tuesday], [Wednesday], [Thrusday], [Friday]]

Actions
    - Atomic actions can swap a row with an empty slot
    - Multi-row actions can swap any 2 rows with each other 

    Both are designed as a tuple with the 2 rows to be swapped

Hard Constraints
    Cannot be more than 2 classes in the same timslot at the same time
    Some courses are required, those must be in the timetable

Soft Constraints
    No morning classes (No classes in slots 1, 2, 3)
    No evening classes (No classes in slots 8, 9, 10)
    No 2 classes next to each other (No adjacent timeslots that both have classes)
    No large gaps (Over 3 timeslots in between)
"""

# Global lookup dictionary that associated days with their 
dayLookup = {'M':0, 'T':1, 'W':2, 'Th':3, 'F':4}

class Course:
    def __init__(self, days, timeslots, required, id):
        # What days the class is
        self.days = days
        # What possible timeslots the class could have
        self.timeslots = timeslots
        # The course is required if this value is 1
        self.required = required
        # The course id
        self.courseId = id
    
    def toString(self):
        print("Course: " ,self.courseId)
        print("    Days: ", self.days)
        print("    Timeslots: ", self.timeslots)
        print("    Numslots: ", self.numslots)
        print("    Required: ", self.required)

class UCTP(Problem):
    def __init__(self, initSolution, schedule):
        self.initial = initSolution
        self.courses = schedule
        self.lookup = {'M':0, 'T':1, 'W':2, 'Th':3, 'F':4}

    def initial_state(self):
        return self.initial

    def actions(self, state):
        actionList = []
        for course in self.courses:
            id = course.courseId
            # Get days of the course
            days = course.days.split(' ')
            # Get timeslots of the course
            timeslots = course.timeslots

            currentSlot = -1
            # Find course in table
            for day in days:
                for slot in timeslots:
                    if(state[self.lookup[day]][slot] == id):
                        currentSlot = slot
                        break
            if(currentSlot == -1):
                return []

            # Check timeslot and say if we can swap moves
            for changeSlot in timeslots:
                if(changeSlot == currentSlot):
                    continue
                goodSlot = self.is_valid_switch(state, currentSlot, changeSlot, course)

                # If we have a good slot, add it to the actionList as a tuple 
                if(goodSlot):
                    actionList.append((currentSlot, changeSlot, id))
        return actionList
    
    def result(self, state, action):
        course = None
        # Find the correct course given the id
        for tempCourse in self.courses:
            if(tempCourse.courseId == action[2]):
                course = tempCourse

        # Get days of the course
        days = course.days.split(' ')

        newState = state
        currentSlot = action[0]
        newSlot = action[1]

        # Iterate through days to get our swapped state
        for day in days:
            # Save value we will overwrite with currentSlots data
            oldVal = state[self.lookup[day]][newSlot]

            # Swap currentSlot to the new slot
            newState[self.lookup[day]][newSlot] = state[self.lookup[day]][currentSlot]

            # Put overwritten value to the currentSlot
            newState[self.lookup[day]][currentSlot] = oldVal

        return newState
    
    # Defines the value of a state, rewards certain states for not violating constraints
    def value(self, state):
        debugVal = False
        # Number of hard constraints violated
        hardConstraintsViolated = 0
        # Number of soft constraints violated
        softConstraints = 0

    # Hard Constraint - Some courses are required
        
        # Search through courses and if required, find it in the schedule
        for course in self.courses:
            courseFound = False
            if(course.required):
                for day in course.days.split(" "):
                    for slot in day:
                        if(state[self.lookup[day]][slot] == course.courseId):
                            courseFound = True
                if(not courseFound):
                    hardConstraintsViolated += 1

    # Soft Constraints
        for day in state:
            # Morning Classes
            slot1 = day[0]
            slot2 = day[1]
            slot3 = day[2]
            if(slot1 != "" or slot2 != "" or slot3 != ""):
                if(debugVal):
                    print('Morning Class violated')
                softConstraints += 1

            # Night Classes
            slot1 = day[-1]
            slot2 = day[-2]
            slot3 = day[-3]
            if(slot1 != "" or slot2 != "" or slot3 != ""):
                if(debugVal):
                    print('Night Class violated')
                softConstraints += 1
            
            # No classes next to each other
            for i in range(len(day) - 1):
                slot1 = day[i]
                slot2 = day[i+1]
                if(slot1 != "" and slot2 != ""):
                    if(debugVal):
                        print('Adjacent Classes violated')
                    softConstraints += 1

            # No classes with large gaps
            for i in range(len(day)):
                slot1 = day[i]
                if(slot1 != ""):
                    j = i+1
                    k = 0
                    while(j < len(day)):
                        if(day[j] != "" and k == 3):
                            if(debugVal):
                                print('Too large gap violated')
                                print('Day: ', day[i], day[j], j, k)
                            softConstraints += 1
                            break
                        j += 1
                        k += 1
                    # for j in range(i, len(day)):
                    #     if(day[j] != "" and j-i >= 3):
                    #         print('Too large gap violated')
                    #         softConstraints += 1
        
        hardConstraintVal = hardConstraintsViolated * 5
        softConstraintVal = softConstraints * 1.5
        C = len(self.courses) * 2

        stateValue = 100 - (softConstraintVal + hardConstraintVal * C)
        if(debugVal):
            print(stateValue, softConstraints, hardConstraintsViolated)
            printTimetable(state)
        return stateValue
    
    # Given a course ID, returns the course associated with that ID
    def find_course(self, id):
        for course in self.courses:
            if(course.courseId == id):
                return course
    
    # Checks if a course can switch to a specified timeslot
    def is_valid_switch(self, state, currentSlot, changeSlot, course):
        days = course.days.split(" ")

        # Iterates through that days that the course is scheduled
        for day in days:
            slotValue = state[self.lookup[day]][changeSlot]
            # Checks if the slot we want to change to is occupied for all days, 
            # If it is then see if the blocking course can swap, if it can return true, if it cant, return false
            if(slotValue != ''):
                courseInSlot = self.find_course(slotValue)

                # Check if 2nd course can fit is available during our slot
                slotOpen = False
                for i in courseInSlot.timeslots:
                    if(currentSlot == i):
                        slotOpen = True
                if(not slotOpen):
                    return False
                
                # Check if the 2nd course can change to our slot by iterating through the days it is scheduled and 
                # seeing if it is clear, if not then we return false
                for course2Day in (courseInSlot.days.split(" ")):
                    secondSlotVal = state[self.lookup[course2Day]][currentSlot]
                    # If the 2nd courses swap space is occupied by something other than the current course or is 
                    # empty then we return false
                    if(secondSlotVal != '' or secondSlotVal != course.courseId):
                        return False
                    
        return True

def printTimetable(timetable):
    lookupTbl = {0:'M', 1:'T', 2:'W', 3:'Th', 4:'F'}
    i = 0
    print("    0  1  2  3  4  5  6  7  8  9  0  1")
    for row in timetable:
        if(i==3):
            print(lookupTbl[i], "", end=" ")
        else:
            print(lookupTbl[i], " ", end=" ")

        for slot in row:
            if(slot == ""):
                print("_", end="  ")
            else:
                print(slot, end="  ")
        i += 1
        print()

# Generates a random inital solution for the problem given a schedule of courses
def generateInit(schedule):
    initSolution = [ ['', '', '', '', '', '', '', '', '', '', '', ''],
                     ['', '', '', '', '', '', '', '', '', '', '', ''],
                     ['', '', '', '', '', '', '', '', '', '', '', ''],
                     ['', '', '', '', '', '', '', '', '', '', '', ''],
                     ['', '', '', '', '', '', '', '', '', '', '', '']]

    for course in schedule:
        # Get days of the course
        days = course.days.split(' ')
        # Get timeslots of the course
        timeslots = course.timeslots

        goodTimeslot = -1
        notValid = 1

        # Loop until we find a valid spot for the course in the init state
        while(notValid):
            if(len(timeslots) == 0):
                return -1
            
            # Get random timeslot to fit course in
            timeslotRandNum = random.randint(0, len(timeslots) -1)
            ## Test the random timeslot ##
            # Set notValid to false and if the timeslot is occupied set it to true
            notValid = 0
            for day in days:
                dayIndex = dayLookup[day]
                if(initSolution[dayIndex][timeslots[timeslotRandNum]] != ''):
                    notValid = 1
            if(notValid == 0):
                goodTimeslot = timeslotRandNum
            else:
                timeslots.pop(timeslotRandNum)

        # Check that we found a valid timeslot
        if(goodTimeslot == -1):
            return -1
        
        # Set course in initSolution
        for day in days:
            dayIndex = dayLookup[day]
            initSolution[dayIndex][timeslots[goodTimeslot]] = course.courseId
        
    return initSolution

'''
Creates a schedule with a specified number of classes
Classes have a specified number of timeslots and random days of the week
'''
def makeSchedule(numslots, numclasses):
    outSchedule = []

    for i in range(0, numclasses):

        # Randomly choose the days of the week each class will take place
        weekDays = ['M', 'T', 'W', 'Th', 'F']
        classDays = (random.randint(1, 47) % 3) + 1
        days = ''
        for j in range(classDays):
            if(j != 0):
                days += ' '
            index = random.randint(0, len(weekDays)-1)
            days += weekDays[index]
            weekDays.pop(index)

        # Randomly choose the timeslots
        timeslots = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
        slots = []
        for _ in range(numslots):
            curSlot = random.randint(0, len(timeslots) - 1)
            slots.append(timeslots[curSlot]-1)
            timeslots.pop(curSlot)

        # Create the course and add it to the list
        newCourse = Course(days, slots, 0, str(i))
        outSchedule.append(newCourse)

    return outSchedule

def runAlgo(algo, initSol, schedule):
    if(algo == 'hill'):
        problem = UCTP(initSol, schedule)
        return hill_climbing(problem)
    
    elif(algo == 'simulated'):
        problem = UCTP(initSol, schedule)
        return simulated_annealing(problem)
    
    elif(algo == 'genetic'):
        problem = UCTP(initSol, schedule)
        problem.initial_state = initSol
        check = False

        while check == False:
            try:
                answer = genetic_search(problem)
                check = True
            except Exception as e:
                check = False

        return answer
    else:
        return -1


def testing(algo):
    print('--- Testing ' + algo + ' algorithm ---')
    # Test cases
    '''
    1. 4 classes, 1-8 timeslots
    2. Linearly increase class amount with 3 timeslots
    3. Benchmark
    
    Data Tracked
        Amount of classes
        Amount of timeslots
        Time it takes to run
        States Visited?
    '''
    # Initial values
    bestSolution = None
    bestVal = 0
    bestClasses = 0
    bestSlots = 0
    totalTime = 0.0
    totalVal = 0
    numRuns = 0

    '''
    This section provides statistics for 1 and 2 (above) combined
    This section tests a base amount of classes with increasing timeslots and 
        a base amount of timeslots with increasing classes
    '''
    print('Starting Timeslot variation')
    # 4 classes, 1-8 timeslots
    for i in range(1, 8):
        # Make init solution
        initSol = -1
        print('\nSchedule Created')
        print('Generating Initial Solution')
        while(initSol == -1):
            # Make schedule
            schedule = makeSchedule(i, 4)
            initSol = generateInit(schedule)

        # Run the algo
        start = time.time()
        solution = runAlgo(algo, initSol, schedule)
        end = time.time()
        numRuns += 1

        solValue = UCTP(solution, schedule).value(solution)

        # Print Individual results
        print('\n   Results for 4 classes, ', i, 'time slots')
        print('Number of classes: 4')
        print('Number of Timeslots: ', i)
        print('Time taken (Milliseconds): ', (end-start) * 1000)
        print('Solution Value: ', solValue)
        printTimetable(solution)

        # Add results for avg
        totalTime += (end - start)
        totalVal += solValue
        if(bestSolution == None or bestVal < solValue):
            bestSolution = solution
            bestVal = solValue
            bestClasses = 4
            bestSlots = i
    # Increase class amounts with 3 timeslots
    t = 0
    j = 4
    print('Starting Class Variation')
    while(t < 10):
        # Make init solution
        initSol = -1
        k = 0
        print('\nSchedule Created')
        print('Generating Initial Solution')
        while(initSol == -1):
            # Make schedule
            schedule = makeSchedule(3, j)
            initSol = generateInit(schedule)
            k += 1
            if(k > 100):
                break
        if(k > 1000 or initSol == -1):
            break  

        # Run the algo
        start = time.time()
        solution = runAlgo(algo, initSol, schedule)
        end = time.time()
        numRuns += 1

        solValue = UCTP(solution, schedule).value(solution)


        # Print Individual results
        print('\n   Results for ', j, 'classes and 3 time slots')
        print('Number of classes: ', j)
        print('Number of Timeslots: ', 3)
        print('Time taken (Milliseconds): ', (end-start) * 1000)
        print('Solution Value: ', solValue)
        printTimetable(solution)


        # Add results for avg
        totalTime += (end - start)
        totalVal += solValue
        if(bestSolution == None or bestVal < solValue):
            bestSolution = solution
            bestVal = solValue
            bestClasses = j
            bestSlots = 3

        # Update while loop condition
        t = (end-start) * 1000
        j += 1
    if(algo != 'genetic'):
    # Print results
        print('\n --- Printing Final Results For Increasing Values ---')
        print('Total Runs: ', numRuns)
        print(f'Total time taken for {numRuns} runs: {totalTime:.3} milliseconds')
        print(f'Average time taken: {(totalTime / numRuns):.3} milliseconds\n')

        print(' - Best Solution - ')
        print('Number classes:', bestClasses)
        print('Number of timeslots:', bestSlots)
        print('Best Solution Value:', bestVal)
        print('Best Solution:')
        printTimetable(bestSolution)



    '''
    This section provides a benchmark of a certain amount of runs on 4 classes and 3 timeslots
    '''
    print('Starting Benchmark')
    # Benchmark test of 100 4 classes and 3 timeslots  
    totalTime = 0
    runs = 10000
    # if(algo == 'genetic'):
    #     runs = 10000
    bestValue = 0
    bestSolution = None
    for i in range(0, runs):
        initSol = -1
        while(initSol == -1):
            # Make schedule
            schedule = makeSchedule(3, 4)
            initSol = generateInit(schedule)

        # Run the algo
        start = time.time()
        solution = runAlgo(algo, initSol, schedule)
        end = time.time()
        numRuns += 1

        solValue = UCTP(solution, schedule).value(solution)
        
        if(bestSolution == None or solValue > bestValue):
            bestSolution = solution
            bestValue = solValue

        totalTime += (end - start)

    print('\n--- Results for 100 Runs of 4 classes and 3 Timeslots ---')
    print('Total Runs:', runs)
    print(f'Total Time: {(totalTime * 1000):.5} milliseconds')
    print(f'Average Time: {((totalTime / runs) * 1000):.5} milliseconds\n')
    
    print('Best Value:', bestValue)
    print('Best Solution:')
    printTimetable(bestSolution)

def debug():
    # Formulate Courses
    class1 = Course('M W F', [4, 5, 7], 0, 'A')
    class2 = Course('T Th', [4, 8], 0, 'B')
    class3 = Course('F', [1, 3, 6], 0, 'C')
    class4 = Course('Th', [2, 6, 9], 0, 'D')
    class5 = Course('M W', [6, 7, 10], 0, 'E')

    schedule = [class1, class2, class3, class4, class5]

    initSolution = generateInit(schedule)
    if(initSolution != -1):
        print('---------- Init Solution ----------')
        printTimetable(initSolution)
    else:
        print(initSolution)

    # Hill-Climbing Steepest Ascent
    print('----- Hill-Climbing Steepest Ascent -----')
    problem1 = UCTP(initSolution, schedule)

    answer = hill_climbing(problem1)
    print('\n--- Hill Climbing Answer ---')
    printTimetable(answer)

    # Genetic
    print()
    print('----- Simulated Annealing -----')
    problem2 = UCTP(initSolution, schedule)

    answer2 = simulated_annealing(problem2)
    print('\n--- Simulated Annealing Answer ---')
    printTimetable(answer2)

    
    print()
    print('----- Genetic -----')
    problem3 = UCTP(initSolution, schedule)
    problem3.initial_state = initSolution
    check = False

    while check == False:
        try:
            answer3 = genetic_search(problem3)
            check = True
        except:
            print('Search failed internally, trying again')
            check = False

    print('\n--- Genetic Answer ---')
    printTimetable(answer3)

def main():
    if(len(sys.argv) == 1):
        print('\nIncorrect usage')
        print('Correct usage > python3 final_project.py [mode] [algorithm]\n')
        print('Mode values: \n   debug - Used for debugging the code\n   tests - Runs the tests for the algorithm specified\n')
        print('''Algorithm values: 
    hill - Runs the tests with the Hill-Climbing Steepest Ascent algorithm
    simulated - Runs the tests with the Simulated Annealing algorithm
    genetic - Runs the tests with the Genetic algorithm\n\n''')
        return -1

    # Get the mode and algo, if no algo supplied for testing, runs all tests
    mode = sys.argv[1]
    if(len(sys.argv) == 3):
        algo = sys.argv[2]
    else:
        algo = 'default'

    # Start testing or debug based on mode
    if(mode == 'debug'):
        print('In debug mode')
        debug()
    else:
        testing(algo)


main()