import constants as c
import pandas as pd
import matplotlib.pyplot as plt
import urllib.request as req
import os

# ============ #

# set the plot style (this one has a grid-like backing)
plt.style.use('ggplot')

# ============ #

def print_sep(txt): print(f'\n{'='*5} {txt} {'='*5}\n')

def get_input(question: str, valid_responses: list[str], default_response: str, default_on_unknown: bool = False) -> str:
    '''
    prompts the user with the provided question until a valid answer is given

    params
    - question: str - question to prompt with
    - valid_responses: list[str] - list of valid responses
    - default_response: str - answer to use on empty input
    - default_on_unknown: bool - whether or not an invalid response should defer to the default

    returns: a response from the list of valid responses
    '''

    response = False
    while response == False:
        # get the response
        response = input(question).lower()

        # if the response is empty, set it to default response
        if response == '': response = default_response

        # go over every valid response and check validity of user response
        isValid = False
        for answer in valid_responses:
            if response == answer:
                isValid = True
                break
        
        # if valid, return it
        if isValid: return response

        # if not valid and default on unknown is set, return default
        if default_on_unknown: return default_response

        # otherwise, keep propmting
        response = False

    return 'This is impossible'

def makePlot(df: pd.DataFrame, filename: str, **kwargs):
    '''
    draws a plot of the requested type using the provided DF, and save it to the filename
    '''

    if not isinstance(df, pd.DataFrame): return
    # make plot of kind
    plot = df.plot(**kwargs)

    # get the plot figure
    fig = plot.get_figure()
    path = f'./plots/{filename}.png'
    create_directory(path)
    # save it
    fig.savefig( # type: ignore
        path, 
        dpi='figure',
        bbox_inches='tight'
    )
    
    # close all plots (doesn't happen automatically - found that out the hard way)
    plt.close('all')

def get_df(file_or_df: str|pd.DataFrame) -> tuple[pd.DataFrame, str]:
    '''
    takes a parameter that is either a filepath to a csv, or a dataframe and returns a dataframe
    '''

    if isinstance(file_or_df, pd.DataFrame): 
        return file_or_df, 'both'

    try:
        load_dataset(file_or_df)
        return pd.read_csv(f'{file_or_df}_words.csv'), file_or_df
    
    except Exception as e:
        print(f'error loading {file_or_df}: {e}')
        return pd.DataFrame(), 'ERR'

def load_dataset(name: str) -> None:
    '''
    steps through the process of downloading the wordlists, 
    parsing them into CSV strings, 
    and saving them to the appropriate files
    '''
    try:
        with open(f'{name}_words.csv', 'r') as file:
            txt = file.read()
            if txt != '': 
                print(f'{name} already populated: skipping download')
                return

    except FileNotFoundError:
        print_sep(f'starting download of {name}')
        data_valid = download_dataset(c.URL[name])

        print_sep(f'parsing {name}')
        parsed_valid = CSVify(data_valid)

        print_sep(f'saving {name}_words_csv')
        save_dataset(name, parsed_valid)

        print_sep(f'{name} downloaded and saved')

def download_dataset(URL: str) -> str:
    '''
    downloads the contents of the URL and returns the decoded utf-8 string
    '''
    try:
        with req.urlopen(URL) as respnse:
            data = respnse.read()
            return data.decode('utf-8')
    
    except Exception as e:
        print(f'error downloading words from {URL}: {e}')
        return ''

def CSVify(data: str) -> str:
    '''
    takes the raw wordlist and maps each line to this format:
    "word,letter1,letter2,letter3,letter4,letter5"
    '''

    # column names
    result = ','.join(c.COL_NAMES)

    # seperate into lines
    words = data.splitlines()

    for word in words:
        # add each word and letters to result
        result += f'\n{word},{','.join(list(word))}'

    return result

def save_dataset(filename: str, data: str) -> None:
    '''
    writes the provided data to the file at the given name
    Args:
        filename (str): path of file to write to. will be created if not existing
        data (str): data to write
    '''
    try: create_directory_and_save(f'{filename}_words.csv', data)
    except Exception as e: print(f'error writing to {filename}: {e}')

def create_directory(path):
    '''
    takes a file path and creates all the folders leading up to that file
    '''
    path_parts = path.split('/')
    trail = '.'
    for n in range(0, len(path_parts) - 1):
        trail = f'{trail}/{path_parts[n]}'
        os.makedirs(trail, exist_ok=True)

def create_directory_and_save(path: str, data) -> bool:
    '''
    takes a file path and data and creates all the folders leading up to that file, then saves the file.

    params
    - path: str - file path
    - data: any - data to save

    returns: bool - True if saved, False if not
    '''
    create_directory(path)
    try:
        with open(path, 'w') as file: file.write(data)
        return True
    except Exception as e:
        print(f'error saving file at {path}: {e}')
        return False

# ============

if __name__ == '__main__':
    load_dataset(c.VALID)
    load_dataset(c.ALL)
