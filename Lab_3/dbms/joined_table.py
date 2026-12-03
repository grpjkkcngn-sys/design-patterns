class JoinedTable:
    def __init__(self, table1, table2, col1, col2):
        self.t1 = table1
        self.t2 = table2
        self.c1 = col1
        self.c2 = col2
        
    def execute(self):
        result = []
        for r1 in self.t1:
            for r2 in self.t2:
                if r1[self.c1] == r2[self.c2]:
                    merged = {**r1.data, **r2.data}
                    result.append(merged)
        return result
