class Vector:
    def __init__(self, *components) -> None:
        self.components = components
        
    def __str__(self) -> str:
        return ", ".join(str(c) for c in self.components)
    
    def __round__(self, n=None):
        return Vector(*(round(c, n) for c in self.components))
    
    def length(self):
        return pow(self.dot(self), 1/2)
            
    def normalize(self):
        return self / self.length()
    
    def normal(self):
        if len(self.components) == 2:
            return Vector(-self.components[1], self.components[0])
                
    def __add__(self, other):
        if isinstance(other, Vector):
            if self & other:
                return Vector(*(a + b for a, b in zip(self.components, other.components)))
            else:
                ValueError("Vectors need to be the same length") 
        elif isinstance(other, (int, float)):
            return Vector(*(component + other for component in self.components))
        else:
            raise TypeError("Unsupported operand type for +")
        
    def __radd__(self, other):
        return self + other
        
    def __sub__(self, other):
        if isinstance(other, Vector):
            if self & other: 
                return Vector(*(a - b for a, b in zip(self.components, other.components)))
            else:
                ValueError("Vectors need to be the same length")
        elif isinstance(other, (int, float)):
            return Vector(*(component + other for component in self.components))
        else:
            raise TypeError("Unsupported operand type for -")
    
    def __mul__(self, scalar):
        if isinstance(scalar, (int, float)):
            return Vector(*(component * scalar for component in self.components))
        else:
            raise TypeError("Unsupported operand type for *")
    
    def __rmul__(self, scalar):
        return self * scalar
    
    def __truediv__(self, scalar):
        if isinstance(scalar, (int, float)):
            return Vector(*(component / scalar for component in self.components))
        else:
            raise TypeError("Unsupported operand type for /")
        
    def __sum__(self):
        return sum(self.components)
        
    def __and__(self, other):
        return isinstance(other, Vector) and len(self.components) == len(other.components)
    
    def dot(self, other):
        if isinstance(other, Vector):
            if self & other: 
                return sum(a * b for a, b in zip(self.components, other.components))
            else:
                ValueError("Vectors need to be the same length")
        else:
            raise TypeError("Unsupported operand type for dot product")
        
    def cross(self, other):
        if isinstance(other, Vector):
            if self & other and len(self.components) == 3:
                a = self.components
                b = other.components
                result = [
                    a[1] * b[2] - a[2] * b[1],
                    a[2] * b[0] - a[0] * b[2],
                    a[0] * b[1] - a[1] * b[0]
                ]
                return Vector(*result)
            else:
                ValueError("Cross product is only defined for 3-dimensional vectors.")
        else:
            raise TypeError("Unsupported operand type for dot product")