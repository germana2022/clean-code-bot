"""This is a poorly structured example file for demonstration purposes."""

import sys
import os
from datetime import datetime

def process_data(a,b,c):
    result = []
    for i in range(len(a)):
        x = a[i]
        y = b[i]
        z = c[i]
        if x>0:
            if y>0:
                if z>0:
                    r=x+y+z
                else:
                    r=x+y-z
            else:
                if z>0:
                    r=x-y+z
                else:
                    r=x-y-z
        else:
            if y>0:
                if z>0:
                    r=-x+y+z
                else:
                    r=-x+y-z
            else:
                if z>0:
                    r=-x-y+z
                else:
                    r=-x-y-z
        result.append(r)
    return result

class DataHandler:
    def __init__(self):
        self.data=[]
        self.results=[]
    def add(self,x):
        self.data.append(x)
    def compute(self):
        for d in self.data:
            self.results.append(d*2)
        return self.results
    def save(self,filename):
        f=open(filename,'w')
        for r in self.results:
            f.write(str(r)+'\n')
        f.close()
    def load(self,filename):
        f=open(filename,'r')
        self.data=[]
        for line in f:
            self.data.append(int(line.strip()))
        f.close()

def main():
    dh=DataHandler()
    dh.load('input.txt')
    dh.compute()
    dh.save('output.txt')

if __name__=='__main__':
    main()
