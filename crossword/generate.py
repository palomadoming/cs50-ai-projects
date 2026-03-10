import sys

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """
        for var in self.domains:                            #for each variable in the dicctionary (self.domains)
            self.domains[var] = {                           #replace the domain (value) of the variable [var]
                word for word in self.domains[var]          #keep the word in the domain that satisfies the condition
                if len(word) == var.length
            }

    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        revised = False
        
        overlap = self.crossword.overlaps[x, y]           #get the overlap between x and y
        if overlap is None:
            return False
        
        i, j = overlap                                    #get the indices of the overlap

        #Iterate through a copy of the domain of x to avoid modifying the set while iterating
        for word_x in set(self.domains[x]):
            #Exists any word_y that matches the overlap?
            has_support = any(
                word_x[i] == word_y[j]
                for word_y in self.domains[y]
            )

            if not has_support:                           #if no word_y matches the overlap, remove word_x from the domain of x
                self.domains[x].remove(word_x)
                revised = True

        return revised

    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        # Create the initial queue of arcs
        if arcs is None:
            queue = []
            for x in self.crossword.variables:                     #for each variable x in the crossword
                for y in self.crossword.neighbors(x):              #for each neighbor y of x
                    queue.append((x, y))                           #add the arc (x, y) to the queue
        else:
            queue = list(arcs)

        # Process the queue of arcs
        while queue:
            x, y = queue.pop(0)                                    #remove the first arc (x, y) from the queue
            
            if self.revise(x, y):                                  #look it there is overlap between x and y (True: if there is a revision, False otherwise)
                
                #if the domain of x is empty, return False (no solution)
                if len(self.domains[x]) == 0:
                    return False
                
                #add new arcs (z, x) to the queue for each neighbor z of x, except y
                for z in self.crossword.neighbors(x):
                    if z != y:
                        queue.append((z, x))

        return True                                            #if arc consistency is enforced and no domains are empty


    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        for v in self.crossword.variables:                    #for each variable in the crossword
            if v not in assignment:                           #if the variable is not in the assignment, return False (assignment is not complete)
                return False
        return True                                           #if all variables are in the assignment, return True (assignment is complete)

    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        # Check if all words in the assignment are unique
        words = set()
        for var in assignment:
            word = assignment[var]

            if word in words:                                 #if the word is already in the set, return false
                return False
            words.add(word)

        # Check if the length is correct
        for var in assignment:
            if len(assignment[var]) != var.length:             #if the length of the word assigned to the variable is not equal to the length of the variable, return false
                return False
            
        # Check if there are any conflicts between neighboring variables (overlaps)
        for var in assignment:
            for neighbor in self.crossword.neighbors(var):                 #for each neighbor of the variable
                if neighbor in assignment:                                 #if the neighbor is in the assignment, check for conflicts (overlaps)

                    overlap = self.crossword.overlaps[var, neighbor]       #get the overlap between the variable and its neighbor
                    if overlap is not None:

                        i, j = overlap                                     #get the indices of the overlap
                        if assignment[var][i] != assignment[neighbor][j]:
                            return False
        
        return True

        

    def order_domain_values(self, var, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """

        def conflicts_count(value):
            count = 0

            for neighbor in self.crossword.neighbors(var):
                #Only neighbors that are not already in the assignment
                if neighbor in assignment:
                    continue

                overlap = self.crossword.overlaps[var, neighbor]
                if overlap is None:
                    continue
                
                i, j = overlap

                #Counts how mane words in the domain of the neighbor would be ruled out.
                for w in self.domains[neighbor]:
                    if value[i] != w[j]:
                        count += 1

            return count
        
        #Sort by the number of conflicts (ascending)
        return sorted(self.domains[var], key=conflicts_count)

    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        unassigned = [v for v in self.crossword.variables if v not in assignment]
        
        #sort by:
        #1) least number of remaining values in the domain (ascending)
        #2) highest degree (descendind, so we use negative degree for sorting)
        unassigned.sort(key=lambda v: (len(self.domains[v]), -len(self.crossword.neighbors(v))))

        return unassigned[0] 

    def backtrack(self, assignment):
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        # 1) If assignment is complete, return it
        if self.assignment_complete(assignment):
            return assignment
        
        # 2) Select an unassigned variable (MRV + Degree heuristic)
        var = self.select_unassigned_variable(assignment)

        # 3) Try values in LCV order
        for value in self.order_domain_values(var, assignment):                 #try first the least restrictive value.

            #Create a new assignment including var = value
            new_assignment = assignment.copy()
            new_assignment[var] = value

            # 4) Check if the new assignment is consistent
            if self.consistent(new_assignment):

                #Recurse
                result = self.backtrack(new_assignment)                          #this try to complete the rest of the crossword.

                if result is not None:
                    return result
                
        # 5) If no value worked, return None (backtrack)
        return None                                         #No solution for this assignment


def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
