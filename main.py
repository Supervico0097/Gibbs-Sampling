import json
import random

# opening json file
with open('byn.json') as file:  # open the json file
    data = json.load(file)

#check if probability tables are correct
list_of_states = {}
for node in data["nodes"]:
    list_of_states[node] = []
    for i in data["relations"][node]["probabilities"]:
        if i.split(",")[-1] not in list_of_states[node]:
            list_of_states[node].append(i.split(",")[-1])

for node in data['relations']:
    for probability in data['relations'][node]['probabilities']:
        sum = data['relations'][node]['probabilities'][probability]
        first = probability.split(',')
        for i in list_of_states[node]:
            temp = first.copy()
            if i != first[-1]:
                temp[-1] = i
                temp1 = ','.join(temp)
                sum += data['relations'][node]['probabilities'][temp1]
        if sum != 1:
            raise Exception('Probability tables are incorrect')






# getting input from user
print("Enter your evidence variables seperated by space from the list {}:".format(data["nodes"]))
entries = list(input().split())

evidence = {}
print("Enter the evidence state of your variables)")
for entry in entries:
    evidence[entry] = input("{} ({}): ".format(entry,list_of_states[entry]))

#ask input of the query
print("Enter your query variables seperated by space from the list {}:".format(data["nodes"]))
entries = list(input().split())

steps = int(input("Please enter number of steps: "))




def markov_blanket(network, node):
    nodes = []

    for parent in network["relations"][node]["parents"]:  # store all parents of the main nodes' children
        nodes.append(parent)

    for x in network["relations"]:  # check all nodes in the the network
        if node in network["relations"][x]["parents"]:  # store the current node if its parent of the main node
            nodes.append(x)
            for parent in network["relations"][x]["parents"]:  # store all parents of the main nodes' children
                if parent != node:
                    nodes.append(parent)

    return nodes  # return the list of markov_blanket


def mcmc(network, evidence, query, iterations):
    # list of states = {'burglary': ['T', 'F'], 'eathquake': ['T', 'F'], ...}
    list_of_states = {}

    # counters for query variables {'eathquake': 0}
    counters = {}

    # list of probabilities for each node
    probabilities = {}

    # list of nodes with thier active state {'burglary': 'T', 'earthquake': 'F'}
    states = {}

    # fill up list_of_states
    for node in network["nodes"]:
        list_of_states[node] = []

        for i in network["relations"][node]["probabilities"]:
            if i.split(",")[-1] not in list_of_states[node]:
                list_of_states[node].append(i.split(",")[-1])

    # set counters
    for variable in query:
        if variable in network["nodes"]:  # make sure that the query variable does exist in the network
            counters[variable] = {}  # initialize counter
            for state in list_of_states[variable]:
                counters[variable][state] = 0
        else:
            raise Exception("Query element {} does not exist in the network".format(variable))
    # print("counters: {}".format(counters))

    # check if the evidence is correct
    for evi in evidence:
        if evi not in network["nodes"]:
            raise Exception("Evidence variable {} does not exist in the network".format(evi))
        elif evidence[evi] not in list_of_states[evi]:
            raise Exception("The state {} is not in the possible states for variable {}".format(evidence[evi], evi))

    # set states for all nodes
    for node in list_of_states:
        if node in evidence:
            states[node] = evidence[node]
        elif node not in evidence and node in network["nodes"]:
            states[node] = list_of_states[node][random.randint(0, len(list_of_states[node]) - 1)]
    # print("states: {}".format(states))

    # set probability of nodes
    for node in list_of_states:
        if node not in evidence and node in network["nodes"]:
            probabilities[node] = {}
            for state in list_of_states[node]:
                probabilities[node][state] = 0

    # print("probabilities: {}".format(probabilities))
    # print()
    # print()

    for iter in range(iterations):

        # choose random node from G - E
        # print(iter)
        random_node = [x for x in list_of_states if x not in evidence][
            random.randint(0, len([x for x in list_of_states if x not in evidence]) - 1)]
        # print("random node: {} ".format(random_node))
        # print()
        MB = markov_blanket(network, random_node)
        # print("Markov Blanket of {}: {} ".format(random_node, MB))
        # print()

        for prob in probabilities[random_node]:

            states[random_node] = prob
            ##############calculate probabilities for all states of random_node
            cond_prob_parents = []  # finding conditional probabilities with parents

            for i in network['relations'][random_node]['parents']:  # for every node in parents:
                cond_prob_parents.append(states[i])
            cond_prob_parents.append(prob)

            # print("P({}|Parent({}): {}".format(random_node, random_node, cond_prob_parents))
            # print()

            con_prob_child = {}
            for i in MB:
                if i not in network['relations'][random_node]['parents'] and random_node in network['relations'][i][
                    'parents']:  # for child nodes in MB
                    con_prob_child[i] = []
                    for j in network['relations'][i]['parents']:  # for every node in parents:
                        con_prob_child[i].append(states[j])
                    con_prob_child[i].append(states[i])

            # print("Probability of children: {}".format(con_prob_child))
            # print()

            # calculate probabilities P(X| Parent)
            parent_probability = network['relations'][random_node]['probabilities'][','.join(cond_prob_parents)]
            # print("Parent probability: {}".format(parent_probability))

            # calculate child probabilities P(children(X)|Parents(children(X)))
            child_probability = 1

            for child in con_prob_child:
                child_probability = child_probability * network['relations'][child]['probabilities'][
                    ','.join(con_prob_child[child])]

            probabilities[random_node][prob] = parent_probability * child_probability

            # print("Probabilities: {}".format(probabilities))

        # calculate alpha and find the probability = alpha * probability
        sum_prob = 0
        for prob in probabilities[random_node]:
            sum_prob += probabilities[random_node][prob]
        alpha = 1 / sum_prob

        for prob in probabilities[random_node]:
            probabilities[random_node][prob] *= alpha
        # print("Probabilities after alpha: {}".format(probabilities))

        # roulette selection
        pick = random.uniform(0, 1)
        current = 0
        for proba in probabilities[random_node]:
            current += probabilities[random_node][proba]
            if current > pick:
                new_state = proba
                break

        states[random_node] = new_state
        # print("states at the end of iteration: {}".format(states))

        ################increase counters###################
        for coun in counters:
            for coun1 in counters[coun]:
                if coun1 == states[coun]:
                    counters[coun][coun1] += 1
    #     print("//////////////////////////////////////////////////////////////")
    #     print("Counters: {}".format(counters))
    #
    # print("Counters before normalizing: {}".format(counters))
    # normalizing counters
    for coun in counters:
        for coun1 in counters[coun]:
            counters[coun][coun1] = counters[coun][coun1] / iterations

    print(counters)


mcmc(data, evidence, entries, steps)

# TO_DO:
# all nodes have defined probabilities


