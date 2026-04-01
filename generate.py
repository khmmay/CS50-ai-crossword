import copy
import sys
import numpy as np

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
        for var in self.domains:
            new_dom=set()
            for word in self.domains[var]:
                if var.length==len(word):
                    new_dom.add(word)
            self.domains[var]=new_dom


    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        revised=False
        tuple=self.crossword.overlaps[x, y]
        if tuple:
            domx_new = set()
            for wordx in self.domains[x]:
                for wordy in self.domains[y]:
                    #if len(wordx)>=pos["x"] and len(wordy)>=pos["y"]:
                        if wordx[tuple[0]]==wordy[tuple[1]]:
                            domx_new.add(wordx)
            revised=self.domains[x]!=domx_new
            if revised:
                self.domains[x] = domx_new
        return revised



    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        if arcs:
            queue=arcs
        else:
            queue=list(self.crossword.overlaps)
        while len(queue)>0:
            x,y =queue.pop(0)
            if self.revise(x,y):
                if len(self.domains[x])==0:
                    return False
                for z in self.crossword.neighbors(x):
                    if z!=y:
                        queue.append((z,x))
        return True

    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        complete=True
        for var in self.crossword.variables:
            if var not in list(assignment.keys()):
                complete=False
        return complete


    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        if len(set(assignment.values())) != len(assignment):
            return False
        for var in assignment.keys():
            if len(assignment[var])!=var.length:
                return False
            #Check for conflicts with neighbors
        for var in assignment.keys():
            neigh=self.crossword.neighbors(var)
            for var2 in neigh:
                overlap = self.crossword.overlaps[var, var2]
                if overlap:
                    if var2 in assignment.keys():
                        if assignment[var][overlap[0]] != assignment[var2][overlap[1]]:
                            return False
        return True

    def order_domain_values(self, var, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """
        ruleoutcount=[]
        words=list(self.domains[var])
        for word in words:
            counter=0
            for var2 in self.crossword.neighbors(var):
                overlap = self.crossword.overlaps[var, var2]
                if overlap:
                    for word2 in list(self.domains[var2]):
                        if word[overlap[0]]!=word2[overlap[1]]:
                            counter+=1
            ruleoutcount.append(counter)
        pairs = list(zip(words, ruleoutcount))
        pairs.sort(key=lambda x: x[1])

        sorted_words = [w for w, _ in pairs]

        return sorted_words

    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        dict={}
        for var in self.crossword.variables:
            if var not in assignment.keys():
                dom_l=len(self.domains[var])
                dict[var]=dom_l
        min_val=min(dict.values())
        lowest_vars=[k for k, v in dict.items() if v ==min_val]
        dict = {}
        for var in lowest_vars:
            dict[var]=len(self.crossword.neighbors(var))
        return max(dict, key=dict.get)

    def backtrack(self, assignment):
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        if not self.consistent(assignment):
            raise AssertionError("Assignment not consistent")
        if self.assignment_complete(assignment):
            return assignment
        var=self.select_unassigned_variable(assignment)
        for value in self.order_domain_values(var,assignment):
            #Create new assignment
            assignment1=assignment.copy()
            assignment1[var]=value
            #Check consistency first
            if not self.consistent(assignment1):
                continue
            #Backup domains
            domains_backup=copy.deepcopy(self.domains)
            #Enforce assignment in domomains
            self.domains[var]={value}
            #Run AC3 on neighbors
            neigh=self.crossword.neighbors(var)
            arcs=[(y,var) for y in neigh]
            if self.ac3(arcs):
                result=self.backtrack(assignment1)
                if result:
                    return result
            #Restore domains
            self.domains=domains_backup
        return None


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

    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
