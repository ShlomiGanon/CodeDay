from datetime import datetime
from User import User
from Student import Student
class ClassRoom:
    _AvilableSlots = {}#{Day: (StartTime , EndTime)}
    
    def __init__(self,AvilableSlots):
        self._AvilableSlots = AvilableSlots
        self.WaitingList = {}
        self.WaitingTimeToUser = {}

    def AddStudentToWaitingList(self, user : User , dt : datetime):
        if isinstance (user , Student):
            if datetime.now() > dt:
                raise Exception("the date time is pass.")

            if user in self.WaitingList:
                raise Exception("the user is alredy in the waiting list.")

            if dt.date() in self._AvilableSlots:
                StartTime,EndTime = self._AvilableSlots[dt.date()]
                if(StartTime <= dt.time() < EndTime):
                   raise Exception("the room is avilable at the given time and date")

            if dt in self.WaitingTimeToUser:
                 raise Exception("the given date and time is waiting to user")

            self.WaitingList[user] = dt
            self.WaitingTimeToUser[dt] = user
        else:
            raise Exception("the given user is not a Student.")