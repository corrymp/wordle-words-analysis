import constants as c
import utils as u
import pandas as pd

# ============ #

def chart(df: pd.DataFrame, prefix: str, type: str) -> None:
    '''
    charts :D
    take a df, prefix, and type and make a bunch of plots:
    - letter1,
    - letter2,
    - letter3,
    - letter4,
    - letter5,
    - totals
    - and all the above
    '''

    # helper fn for making the plot from an index
    def plot(index, name): u.makePlot(df[index], f'{type}/{prefix}-{name}', kind='bar')

    # plot all indexes
    plot([c.L1], 'letter-1')
    plot([c.L2], 'letter-2')
    plot([c.L3], 'letter-3')
    plot([c.L4], 'letter-4')
    plot([c.L5], 'letter-5')
    plot([c.TTL], 'total-usage')
    
    # plot ALL indexes
    plot([c.L1,c.L2,c.L3,c.L4,c.L5,c.TTL], 'mixed')

def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    '''
    takes the dataframe and normalizes the values to 0-1
    '''

    # helper fn
    def norm(row, min, max): return (row - min) / (max - min)

    # min and max values for each column
    mins = df.min()
    maxs = df.max()

    # populate the results
    normalized = {}
    for n in range(0, 6):
        idx = c.COL_LIST_TTL[n]
        normalized[idx] = norm(df[idx], mins.iloc[n], maxs.iloc[n])

    # newly normalized df
    return pd.DataFrame(normalized)

def count_letters(df: pd.DataFrame) -> pd.DataFrame:
    '''
    get totals for each letter in each space
    '''

    def alpha_0s():
        '''
        helper fn to pre-fill 0s
        '''
        obj = {}
        for l in c.ALPHA: obj[l] = 0
        return obj

    # convert df to matrix
    letter_list = [ df[idx].to_list() for idx in c.COL_LIST ]

    # containers for letter counts (letter1, letter2, letter3, letter4, letter5, total)
    letter_counts = [ alpha_0s() for _ in range(0, 6)]

    # go over each letter in each space and increment accordingly
    for i in range(0, 5):
        for l in letter_list[i]:
            letter_counts[i][l] += 1
            letter_counts[5][l] += 1

    # populate the results
    result = {}
    for n in range(0, 6):
        result[c.COL_LIST_TTL[n]] = letter_counts[n]

    # nice new dataframe
    return pd.DataFrame(result)

def sort_letters(df: pd.DataFrame) -> pd.DataFrame:
    '''
    takes a dataframe and returns one where all the letters are sorted a-z top-to-bottom
    '''

    result = {}

    def populate_col(n):
        '''
        helper fn to get a sorted list from the df
        '''
        # get list
        r = df[n].to_list()
        # sort list
        r.sort()
        # set result col to list
        result[n] = r

    # fill the result cols
    [ populate_col(c.COL_LIST[n]) for n in range(0, 5) ]

    # return new df
    return pd.DataFrame(result)

def main_with(name: str|pd.DataFrame) -> pd.DataFrame:
    '''
    run the main functions with the given dataframe
    '''

    # convert the df/name to a df and name
    df, name = u.get_df(name)

    u.print_sep(f'sorting {name}')
    sorted = sort_letters(df)
    
    u.print_sep(f'counting {name}')
    counted = count_letters(sorted)
    
    u.print_sep(f'normalizing {name}')
    normalized = normalize_df(counted)

    # plot 'em
    u.print_sep(f'plotting {name} (basic)')
    chart(counted, 'basic', name)
    
    u.print_sep(f'plotting {name} (normalized)')
    chart(normalized, 'normalized', name)

    u.print_sep(f'finished {name}')
    return df

def main() -> None:
    # run everything with the 'valid' word list
    valid_df = main_with(c.VALID)

    # run everything with the 'all' word list
    all_df = main_with(c.ALL)

    # merge the 'valid' and 'all' dataframes into one
    both_df = pd.merge(valid_df, all_df, how='outer')

    # run everything with a combined word list
    main_with(both_df)

# ============ #

if __name__ == '__main__': main()
