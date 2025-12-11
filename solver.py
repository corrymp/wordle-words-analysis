import constants as c
import utils as u
import pandas as pd

# ============ #

#region check letter
def is_green(word, guess, i): 
    '''
    simple helper to check if the letter at a given index should be green.
    '''
    if i < 0 or i > 5: return False
    return word[i] == guess[i]

def is_yellow(word, guess, i):
    '''
    helper to check if the letter at the given index should be yellow. 
    Inspired by [the method used in Kilordle by jonesnxt](https://github.com/jonesnxt/kilordle/blob/main/src/util/isYellow.ts)
    '''
    # should never happen but who knows
    if i < 0 or i > 5: return False

    # convert strings to lists
    word = list(word)
    guess = list(guess)

    # the letter in question
    l = guess[i]

    # in this case it's green
    if word[i] == l: return False

    # counters
    num_misplaced = 0
    num_prev_misplaced = 0

    # for each letter in the word and guess...
    for j in range(0, 5): 
        # if word[j] matches letter and guess[j] does not match letter, add one to counter 1
        if word[j] == l and guess[j] != l: num_misplaced += 1
        # if guess[j] matches letter and word[j] does not match letter AND we have not reached the position of letter yet, add one to counter 2
        if j < i and guess[j] == l and word[j] != l: num_prev_misplaced += 1
    
    # if counter 2 is less than counter 1: true
    # if counter 2 is greater than or equal to counter 1: false
    return num_prev_misplaced < num_misplaced

def is_gray(word, guess, i): 
    '''
    simple helper to check if the letter at a given index should be gray (IE: not yellow/green).
    '''
    if i < 0 or i > 5: return False
    return (not is_green(word, guess, i)) and (not is_yellow(word, guess, i))
#endregion

#region check word

'''
computes whether each letter in a given guess is <yellow|green|gray> based on a given answer
'''
def greens(word: str, guess: str) -> list[bool]: return [is_green(word, guess, n) for n in range(0,5)]
def yellows(word: str, guess: str) -> list[bool]: return [is_yellow(word, guess, n) for n in range(0,5)]
def grays(word: str, guess: str) -> list[bool]: return [is_gray(word, guess, n) for n in range(0,5)]

def colors(word: str, guess: str) -> list[str]:
    '''
    computes the colorings for a given guess based on the given answer
    '''

    # gets the color truth values for each letter
    g = greens(word, guess)
    y = yellows(word, guess)
    r = grays(word, guess)

    # map the truth values to the letter representations
    return ['g' if g[n] else 'y' if y[n] else '_' if r[n] else '?' for n in range(0,5)]

#endregion

def get_possible(guess_, colors_, possible_words, initial_words):
    '''
    checks a given guess and colors against every remaining word to find remaining possibilities
    '''

    # if possible_words is a DF, keep it as itself; otherwise, set it to a new DF using the initial state 
    if isinstance(possible_words, pd.DataFrame): possible_words = possible_words
    else: possible_words = pd.DataFrame(initial_words)

    # convert string to list
    colors = list(colors_)
    guess = list(guess_)

    # for each letter in colors...
    for n in range(0,5):
        # just stop now if there are no more possible words
        if len(possible_words) == 0: return possible_words

        # color to check
        color = colors[n]

        def filter_green(word): return is_green(word, guess, n)
        def filter_yellow(word): return is_yellow(word, guess, n)
        def filter_gray(word): return is_gray(word, guess, n)

        # filter the remaining words based on the guess, colors, and current index
        if color == 'g': 
            filtered = possible_words[c.WORD].apply(filter_green)
        elif color == 'y': 
            filtered = possible_words[c.WORD].apply(filter_yellow)
        else: 
            filtered = possible_words[c.WORD].apply(filter_gray)

        possible_words = possible_words[filtered]

    return possible_words

def solve(guesses: list[str], colors: list[str], initial_words: pd.DataFrame) -> pd.DataFrame|None|str:
    '''
    gets all possible solutions based on a given set of guesses and colors using the provided initial words
    '''
    # if the lengths don't align, then it can't solve. This should never happen using the solver
    if len(guesses) != len(colors): return 'guess-color mismatch'

    # initial state is set to None so check_word populates it with initial_words
    possible_words = None

    # for all the guesses...
    for n in range(0, len(guesses)): 
        # set the possible words to the filtered results of checking the word
        possible_words = get_possible(guesses[n], colors[n], possible_words, initial_words)

    return possible_words

def run_solver():
    '''
    simple text interface to make the solver usable outside Jupyter
    '''

    u.print_sep('Solver')
    wl = False
    guesses = []
    colors = []
    next_guess = True

    if u.get_input('Word list to use: (all/Valid) ', ['all', 'valid'], 'valid') == 'all':
        v, _ = u.get_df(c.VALID)
        a, _ = u.get_df(c.ALL)
        wl = pd.merge(v, a, how='outer')
    
    else:
        wl, _ = u.get_df(c.VALID)
        

    print('\n\nWhat has already been guessed, and what were the colors?\n'
        'Enter in this format: `rocky g_gy_`\n'
        '(in this example, the guess was ROCKY and the first and third letters were green, and the fourth was yellow)\n'
        'Should be only 5-letter words. Seperate word and colors with a space.\n'
        'Press enter with nothing to continue.\n')

    while next_guess != '':
        next_guess = input('Add word... ')
        if next_guess == '':
            break

        if len(next_guess) != 11: 
            print('\nPlease follow the required format. (`rocky g_gy_`)\n')

        else:
            guess, color = next_guess.split(' ')

            if len(guess) != 5 or len(color) != 5:
                print('\nThat\'s not a 5 letter word, but I\'m not mad: only disappointed.\n')

            else:
                guesses.append(guess)
                colors.append(color)

    print('Alright, time to solve...')

    result = solve(guesses, colors, wl)

    if isinstance(result, pd.DataFrame): print(result[c.WORD])
    elif isinstance(result, str): print(result)
    else: print('idk none I guess')

    u.print_sep('End Solver')

    return result

# ============ #

if __name__ == '__main__': run_solver()
