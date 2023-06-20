class MultiDimArray:
    def __init__(self, shape):
        self.shape = shape
        self.size = 1
        for dim in shape:
            self.size *= dim
        self.array = [None] * self.size
    
    def get_index(self, indices):
        # if len(indices) != len(self.shape):
        #     raise ValueError("Number of indices does not match number of dimensions")
        index = 0
        for i in range(len(indices)):
            # if indices[i] >= self.shape[i]:
            #     raise IndexError("Index out of range")
            index += indices[i] * self.size // self.shape[i+1] if i < len(indices)-1 else indices[i]
        return index
    
    def __getitem__(self, indices):
        index = self.get_index(indices)
        return self.array[index]
    
    def __setitem__(self, indices, value):
        index = self.get_index(indices)
        self.array[index] = value

a = MultiDimArray((3,3))
cnt = 0
for i in range(3):
    for j in range(3):
        a.__setitem__((i,j),cnt)
        cnt += 1
for i in range(3):
    for j in range(3):
        print(a.get_index((i,j)),end = " ")
    print()
    