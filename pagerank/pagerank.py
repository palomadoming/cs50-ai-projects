import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    N = len(corpus)                                   # Total number of pages in the corpus
    probs = {}                                        # Dictionary to store the probability distribution

    links = corpus[page]                              # Get the set of links from the current page (values of dictionary)

    # Case 1: Page has no outgoing links
    # Treat it as linking to all pages in the corpus (including itself)
    if len(links) == 0:
        for p in corpus:
            probs[p] = 1 / N                          # Uniform probability over all pages
        return probs
    
    # Case 2: Page has outgoing links

    # Base probability assigned to every page:
    # With probability (1 - damping_factor), choose any page at random
    base = (1 - damping_factor) / N
    for p in corpus:
        probs[p] = base

    # Distribute the damping_factor probability mass
    # equally among all outgoing links from the current page
    link_prob = damping_factor / len(links)
    for linked_page in links:
        probs[linked_page] += link_prob

    return probs


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    #Initialize visit counts
    counts = {page: 0 for page in corpus}

    #Choose initial page at random
    current_page = random.choice(list(corpus.keys()))

    for _ in range(n):
        #count current visit
        counts[current_page] += 1

        #Get transition probabilities for current page
        model = transition_model(corpus, current_page, damping_factor)

        #Choose next page based on distribution
        pages = list(model.keys())                                                   # Extract all possible next pages (the dictionary keys)
        probabilities = list(model.values())                                         # Extract the corresponding probabilities for each page (the dictionary values)
        current_page = random.choices(pages, weights=probabilities, k=1)[0]

    #Convert counts to probabilities
    pagerank = {page: counts[page] / n for page in counts}                           # For each page, divide the number of visits by the total number of samples (n)

    return pagerank


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    #Total number of pages in the corpus
    N = len(corpus)

    #Initialize each page's rank to 1 / N (uniform distribution)
    ranks = {page: 1 / N for page in corpus}

    #Repeat until convergence
    while True:

        #Dictionary to store updated PageRank values
        new_ranks = {}

        #Compute new PageRank for each page
        for page in corpus:

            #Start with the base PageRank value (1 - damping_factor) / N
            #This represents the probability of randomly jumping to this page from anywhere.
            new_rank = (1 - damping_factor) / N

            #Add contributions from all pages that link to this page
            for possible_page in corpus:

                #If possible_page has outgoing links
                if len(corpus[possible_page]) != 0:
                    #If it links to the current page, add its contribution
                    if page in corpus[possible_page]:
                        #Add its contribution: (damping_factor * rank of possible_page) / (number of outgoing links from possible_page)
                        new_rank += (
                            damping_factor * ranks[possible_page] / len(corpus[possible_page])

                        )
            
                #If possible_page has no outgoing links, treat it as linking to all pages in the corpus
                else:
                    new_rank += (
                        damping_factor * ranks[possible_page] / N
                    )
            
            #Store computed rank for this page
            new_ranks[page] = new_rank
                
        #Check convergence: If no PageRank value changes by more than 0.001, stop
        converged = True
        for page in ranks:
            if abs(new_ranks[page] - ranks[page]) > 0.001:
                converged = False
                break

        #Update ranks for next iteration
        ranks = new_ranks

        #Stop if converged
        if converged:                                 #If converged is True (the difference between old and new ranks is less than or equal to 0.001 for all pages).
            break

    return ranks



if __name__ == "__main__":
    main()
