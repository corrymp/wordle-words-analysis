import constants as c
import utils as u
import solver as s
import pandas as pd

# ============ #

def sort_percentage(df: pd.DataFrame):
    '''
    sorts the DF along the `%` column

    param: df: pd.DataFrame - dataframe to sort
    
    returns:
    - the sorted DF
    - the head and tail of the sorted DF
    '''
    sorted = df.sort_values(by='%', ascending=True)
    sorted_ends = pd.merge(sorted.head(), sorted.tail(), how='outer')
    return sorted, sorted_ends

def get_percentage(df: pd.DataFrame):
    '''
    sums the df and stores the results based on a percentage of the whole
    '''

    not_average = df.drop(columns=['average'])

    summed = not_average.sum(axis=1)
    total = not_average.shape[0]
    percentage = (summed / total) * 100

    u.print_sep('summed')
    print(summed)

    u.print_sep('total')
    print(total)

    u.print_sep('percentage')
    print(percentage)

    u.print_sep('shape')
    print(df.shape, summed.shape)

    new_df = pd.DataFrame(df)
    new_df['%'] = percentage

    return new_df

def run_with_portion(colors, words):
    '''
    gets a df of every possible result from a list of color combinations
    '''
    # result object
    result = {}

    total = len(words)

    # populate results for all the words and colors with the length of the returned value
    for word in words:
        # set the branch of the result object if not already set
        total_possible = 0
        total_eleminated = 0
        result['average'] = {}

        for color in colors:
            result[color] = result.get(color, {})
            res = s.get_possible(word, color, None, words[words != word])

            count = len(res)
            if count > 0: 
                total_possible += 1
                total_eleminated += total - count

            # set the leaf of the result object 
            result[color][word] = count

        if total_possible > 0:
            avg = total_eleminated / total_possible
        else: 
            avg = 0

        result['average'][word] = avg

    # return new dataframe of results
    df = pd.DataFrame(result)
    print(df)
    return df

def run_with_everything(words): 
    '''
    kills python
    it's a LOT of words
    '''
    return run_with_portion(get_every_color_combination(), words)

def get_every_color_combination():
    '''
    makes a list of every possible letter-color combination - 1 (all green)
    green: 'g'
    yellow: 'y'
    gray: '_'
    '''
    # the values used for each color and the result list
    colors = ['g','y','_']

    # all greens will always have one answer: the word itself, and 4 green 1 yellow is impossible
    skips = []# ['ggggg', 'ggggy', 'gggyg', 'ggygg', 'gyggg', 'ygggg']

    r = []
    
    for c1 in colors:
        for c2 in colors:
            for c3 in colors:
                for c4 in colors:
                    for c5 in colors:
                        c = f'{c1}{c2}{c3}{c4}{c5}' 
                        if c not in skips:
                            r.append(c)
    return r

def populate_dataset(combinations):
    u.print_sep('Fetching')
    valid_df, _ = u.get_df(c.VALID)

    if True:# u.get_input('Would you like to use the full dataset of 2000+ (slow), or a random selection of 100 (also slow)? (F/r)', ['f','r'], 'f') == 'r':
        valid_df = valid_df.sample(100)

    if False:# u.get_input('Reduce number of color combinations being checked against? (y/N)', ['y','n'], 'n') == 'y':
        combinations = pd.Series(combinations).sample(100).to_list()

    u.print_sep('Calculating')
    df = run_with_portion(combinations, valid_df[c.WORD])

    u.print_sep('Saving CSV')
    df.to_csv('./word-reduction.csv', sep='\t')

    return df

def load():
    '''
    takes over half an hour to run if not already populated
    '''

    df = None

    # get color combinations for later and to help establish the proper data types
    combinations = get_every_color_combination()

    dtypes = {}
    for d in combinations: dtypes[d] = int

    if True:#u.get_input('Would you like to load pre-existing data? (Y/n) ', ['y','n'], 'y') == 'y':
        try:
            df = pd.read_csv('./word-reduction.csv', sep='\t', dtype=dtypes, index_col=0)

        except FileNotFoundError:
            if u.get_input('dataset not found. Contructing it will take a LONG time. Proceed? (y/N)', ['y', 'n'], 'n') == 'n':
                return 'EXIT'

    if not isinstance(df, pd.DataFrame):
        df = populate_dataset(combinations)

    return pd.DataFrame(df)

def main():
    u.print_sep('Loading dataset')
    df = load()
    if (isinstance(df, str) and df == 'EXIT') or not isinstance(df, pd.DataFrame): return 0

    u.print_sep('Data')
    print(df)

    u.print_sep('Summing results')
    summed = get_percentage(df)
    summed_ends = pd.merge(summed.head(), summed.tail(), how='outer')
    sorted, sorted_ends = sort_percentage(summed)
    ends_sorted, ends_sorted_ends = sort_percentage(summed_ends)

    if u.get_input('Make plots plots takes a long time. You will get to choose for each plot. Continue? (Y/n)', ['y', 'n'], 'y', True) == 'y':
        if u.get_input('Plot raw results? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting results')
            u.makePlot(df, 'word-reduction/raw/bar', kind='bar')
            u.makePlot(df, 'word-reduction/raw/barh', kind='barh')

        if u.get_input('Plot sums? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting sums')
            u.makePlot(summed[['%', 'average']], 'word-reduction/sums/bar', kind='pie', y='%')
            u.makePlot(summed[['%', 'average']], 'word-reduction/sums/barh', kind='barh')
            u.makePlot(summed[['%', 'average']], 'word-reduction/sums/bar', kind='bar')

        if u.get_input('Plot sum ends? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting ends')
            u.makePlot(summed_ends[['%', 'average']], 'word-reduction/sum-ends/pie', kind='pie', y='%')
            u.makePlot(summed_ends[['%', 'average']], 'word-reduction/sum-ends/barh', kind='barh')
            u.makePlot(summed_ends[['%', 'average']], 'word-reduction/sum-ends/bar', kind='bar')

        if u.get_input('Plot (sorted) sums? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting (sorted) sums')
            u.makePlot(sorted[['%', 'average']], 'word-reduction/sorted/pie', kind='pie', y='%')
            u.makePlot(sorted[['%', 'average']], 'word-reduction/sorted/barh', kind='barh')
            u.makePlot(sorted[['%', 'average']], 'word-reduction/sorted/bar', kind='bar')

        if u.get_input('Plot (sorted) ends? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting (sorted) ends')
            u.makePlot(sorted_ends[['%', 'average']], 'word-reduction/sorted/pie', kind='pie', y='%')
            u.makePlot(sorted_ends[['%', 'average']], 'word-reduction/sorded-ends/barh', kind='barh')
            u.makePlot(sorted_ends[['%', 'average']], 'word-reduction/sorded-ends/bar', kind='bar')

        if u.get_input('Plot (sorted) sum ends? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting (sorted) sum ends')
            u.makePlot(ends_sorted[['%', 'average']], 'word-reduction/ends-sorted/pie', kind='pie', y='%')
            u.makePlot(ends_sorted[['%', 'average']], 'word-reduction/ends-sorted/barh', kind='barh')
            u.makePlot(ends_sorted[['%', 'average']], 'word-reduction/ends-sorted/bar', kind='bar')

        if u.get_input('Plot (sorted) sum ends ends? (Y/n)', ['y', 'n'], 'y', True) == 'y':
            u.print_sep('Plotting (sorted) sum ends ends')
            u.makePlot(ends_sorted_ends[['%', 'average']], 'word-reduction/ends-sorted-ends/pie', kind='pie', y='%')
            u.makePlot(ends_sorted_ends[['%', 'average']], 'word-reduction/ends-sorted-ends/barh', kind='barh')
            u.makePlot(ends_sorted_ends[['%', 'average']], 'word-reduction/ends-sorted-ends/bar', kind='bar')
           
    u.print_sep('Done')
    return df, summed, sorted, sorted_ends

# ============ #

if __name__ == '__main__': main()
