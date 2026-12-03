import datetime
print(datetime.MAXYEAR)
try: datetime.datetime(10000,1,1)
except ValueError as e: print("ValueError:",e)
print(datetime.date.max)
datetime.MAXYEAR = 99999
try: datetime.datetime(10000,1,1)
except ValueError as e: print("after MAXYEAR=99999 still ValueError:",e)
print(datetime.MINYEAR)
