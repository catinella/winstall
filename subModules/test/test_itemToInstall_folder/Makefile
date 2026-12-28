.PHONY:	all clean cleanall

all:		myapp

myapp:	myapp.c
		gcc -Wall -o $@ myapp.c

clean:
		rm -f *.o

cleanall:	clean
		rm -f myapp
