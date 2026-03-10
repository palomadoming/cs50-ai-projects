import csv
import itertools
import sys

PROBS = {

    # Unconditional probabilities for having gene
    "gene": {
        2: 0.01,
        1: 0.03,
        0: 0.96
    },

    "trait": {

        # Probability of trait given two copies of gene
        2: {
            True: 0.65,
            False: 0.35
        },

        # Probability of trait given one copy of gene
        1: {
            True: 0.56,
            False: 0.44
        },

        # Probability of trait given no gene
        0: {
            True: 0.01,
            False: 0.99
        }
    },

    # Mutation probability
    "mutation": 0.01
}


def main():

    # Check for proper usage
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")
    people = load_data(sys.argv[1])

    # Keep track of gene and trait probabilities for each person
    probabilities = {
        person: {
            "gene": {
                2: 0,
                1: 0,
                0: 0
            },
            "trait": {
                True: 0,
                False: 0
            }
        }
        for person in people
    }

    # Loop over all sets of people who might have the trait
    names = set(people)
    for have_trait in powerset(names):

        # Check if current set of people violates known information
        fails_evidence = any(
            (people[person]["trait"] is not None and
             people[person]["trait"] != (person in have_trait))
            for person in names
        )
        if fails_evidence:
            continue

        # Loop over all sets of people who might have the gene
        for one_gene in powerset(names):
            for two_genes in powerset(names - one_gene):

                # Update probabilities with new joint probability
                p = joint_probability(people, one_gene, two_genes, have_trait)
                update(probabilities, one_gene, two_genes, have_trait, p)

    # Ensure probabilities sum to 1
    normalize(probabilities)

    # Print results
    for person in people:
        print(f"{person}:")
        for field in probabilities[person]:
            print(f"  {field.capitalize()}:")
            for value in probabilities[person][field]:
                p = probabilities[person][field][value]
                print(f"    {value}: {p:.4f}")


def load_data(filename):
    """
    Load gene and trait data from a file into a dictionary.
    File assumed to be a CSV containing fields name, mother, father, trait.
    mother, father must both be blank, or both be valid names in the CSV.
    trait should be 0 or 1 if trait is known, blank otherwise.
    """
    data = dict()
    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"]
            data[name] = {
                "name": name,
                "mother": row["mother"] or None,
                "father": row["father"] or None,
                "trait": (True if row["trait"] == "1" else
                          False if row["trait"] == "0" else None)
            }
    return data


def powerset(s):
    """
    Return a list of all possible subsets of set s.
    """
    s = list(s)
    return [
        set(s) for s in itertools.chain.from_iterable(
            itertools.combinations(s, r) for r in range(len(s) + 1)
        )
    ]


def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Compute and return a joint probability.

    The probability returned should be the probability that
        * everyone in set `one_gene` has one copy of the gene, and
        * everyone in set `two_genes` has two copies of the gene, and
        * everyone not in `one_gene` or `two_gene` does not have the gene, and
        * everyone in set `have_trait` has the trait, and
        * everyone not in set` have_trait` does not have the trait.
    """
    p_total = 1

    def gene_count(name):
        if name in two_genes:                    #if person has 2 genes, return 2
            return 2
        if name in one_gene:                     #if person has 1 gene, return 1
            return 1
        return 0                                 #if person has 0 genes, return 0
    
    def pass_prob(parent_name):
        g = gene_count(parent_name)
        m = PROBS["mutation"]
        if g == 2:                               #if parent has 2 genes, they pass on a gene with probability 1 - m
            return 1 - m
        if g == 1:                               #if parent has 1 gene, they pass on a gene with probability 0.5
            return 0.5
        return m                                 #if parent has 0 genes, they pass on a gene with probability m (mutation)
    
    for person in people:
        genes = gene_count(person)               #genes can be 0, 1 or 2
        trait = person in have_trait             #trait is True if person in in have_trait, False otherwise

        mother = people[person]["mother"]        #search for mother and father of person in people dictionary
        father = people[person]["father"]

        # 1) gene probability
        if mother is None and father is None:    #if person has no parents, use unconditional probability
            p_gene = PROBS["gene"][genes]        #it can be: PROBS["gene"][0], PROBS["gene"][1] or PROBS["gene"][2]
        else:    #if person has parents. 
            p_m = pass_prob(mother)              #probability that mother passes on a gene
            p_f = pass_prob(father)              #probability that father passes on a gene

            if genes == 2:                       #if son has 2 genes, both parents must pass on a gene.
                p_gene = p_m * p_f
            elif genes == 1:
                p_gene = p_m * (1 - p_f) + (1 - p_m) * p_f     #if son has 1 gene, either: mother passes and father doesn't OR mother doesn't pass and father does.
            else:    # genes == 0
                p_gene = (1 - p_m) * (1 - p_f)                 #if son has 0 genes, neither parent can pass on a gene.

        # 2) trait probability
        p_trait = PROBS["trait"][genes][trait]                 #probability of having the trait given: genes (0, 1 or 2) and trait (True or False)

        p_total *= p_gene * p_trait                            #overall probability, is the product of gene probability and trait probability for each person
                                                               #p_total is updated for each person in people, and at the end of the loop it will be the joint probability of the entire configuration (genes and traits).
    return p_total


def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Add to `probabilities` a new joint probability `p`.
    Each person should have their "gene" and "trait" distributions updated.
    Which value for each distribution is updated depends on whether
    the person is in `have_gene` and `have_trait`, respectively.
    """
    for person in probabilities:

        # Update gene distribution
        if person in two_genes:
            genes = 2
        elif person in one_gene:
            genes = 1
        else:
            genes = 0

        # Update trait distribution
        has_trait = person in have_trait

        #Sum up the joint probability p 
        probabilities[person]["gene"][genes] += p
        probabilities[person]["trait"][has_trait] += p


def normalize(probabilities):
    """
    Update `probabilities` such that each probability distribution
    is normalized (i.e., sums to 1, with relative proportions the same).
    """
    for person in probabilities:

        # Normalize gene distribution
        gene_total = sum(probabilities[person]["gene"].values())                 #This is the sum: gene[0] + gene[1] + gene[2]

        for gene in probabilities[person]["gene"]:
            probabilities[person]["gene"][gene] /= gene_total                    #Divide each value between the total
        
        # Normalize trait distribution
        trait_total = sum(probabilities[person]["trait"].values())

        for trait in probabilities[person]["trait"]:
            probabilities[person]["trait"][trait] /= trait_total


if __name__ == "__main__":
    main()
