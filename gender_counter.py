import datetime
print("Press ctrl+c to break at any time.\n\n\n")
corpus_name = input("Type the name of the corpus which your examples are from: ")
conllu_name = input("Once you have done the following -- " \
"\n\n1. Downloaded your query results as a CSV" \
"\n2. Run your results through the code \"isolate_midline.py\"" \
"\n3. Pasted the output from this into UDPipe parser (model = \"czech-pdt-ud-2.15-241121\")" \
"\n4. Downloaded the results as a .conllu file (\"Save Output File\")" \
"\n5. Renamed the conllu to a name of your choice" \
"\n\n-- type the name of your conllu here (case sensitive, including \".txt\"): "
)
construction_type = input("\nType the name of the kind of construction you are investigating (e.g. zero-copula" \
", explanatory instrumental etc.): ")

deprel = input("\nWith this in mind, type the name of the dependency relation (\"deprel\") of predicatives in your construction to the head: ")


with open(conllu_name, "r", encoding = "utf-8") as f: #opens whichever conllu has been named by the user
            data = f.readlines()

tkn_list = [] #creates an empty list to be filled with a dictionary consisting of the tagged properties of each token

for line in data: #ensuring no indexing errors caused by empty lines
    if not line:
        continue
    elif len(line) <= 1:
        continue
    elif line.startswith("#"):
        continue
    else:
        split_line = line.split("\t")
        tkn_properties = dict(word_position = split_line[0], form = split_line[1], #creates a dictionary for the properties of each token,
                            lemma = split_line[2], POS = split_line[3], #represented by one line in the conllu.
                            morph = split_line[5], head = split_line[6], 
                            relation = split_line[7])
        tkn_list.append(tkn_properties)

# print(tkn_list) will now display the entire contents of the conllu as a list of dicitonaries


category_count = {"masc" : 0, "masc_animate": 0, "masc_personal" : 0, "masc_non-personal" : 0, "masc_inanimate" : 0, "masc_concrete" : 0, "masc_non-concrete" : 0, "fem" : 0, "fem_animate" : 0, "fem_personal" : 0, "fem_non-personal" : 0, "fem_inanimate" : 0, "fem_concrete" : 0, "fem_non-concrete" : 0, "neut" : 0, "neut_animate" : 0, "neut_personal" : 0, "neut_non-personal" : 0, "neut_inanimate" : 0, "neut_concrete" : 0, "neut_non-concrete" : 0, "neut_vnoun" : 0}


category_lists = {}

for key in category_count.keys(): #creates another dictionary to store lists of each occurrence of each category of noun, for lookup purposes
    category_lists.update({key:[]})



relevant_tokens_unordered = []

relevant_tokens = []

for tkn_properties in tkn_list: #filters out the tokens that do not have the 'deprel' we are looking for
    if tkn_properties["relation"] == deprel: #and (tkn_properties["POS"] == "NOUN" or tkn_properties["POS"] == "PROPN"):
        relevant_tokens_unordered.append(tkn_properties)

def reorder(tkn_list, rod): #this can only work with categories already given by the conllu, but will reduce the 
    #number of loops I have to write #rod as in the Czech word, which encompasses both gender and animacy -- since I will use this on both
    #the gender groupings and the masc an/inan groupings
    for tkn_properties in tkn_list:
        if f"Gender={rod.title()}" in tkn_properties["morph"] or f"Animacy={rod}" in tkn_properties["morph"]:
            relevant_tokens.append(tkn_properties)
    return(tkn_list, relevant_tokens)

reorder(relevant_tokens_unordered, "Anim")
reorder(relevant_tokens_unordered, "Inan")
reorder(relevant_tokens_unordered, "Fem")
reorder(relevant_tokens_unordered, "Neut")

# print(relevant_tokens)

print("\n\n\n\n")


def ask_for_properties(category, lemma):
    print(f"\n\n\n\nNOUN: >> {lemma} <<\n\nIs this {category[1].lower()} or {category[2].lower()}?")
    y_or_n_answer = input(f"\n\nType \"y\" for {category[1].lower()}, or \"n\" for {category[2].lower()}: ")
    if y_or_n_answer == "y":
        polarity = category[1]
    else:
        polarity = category[2]
    return polarity


def modify_morph(current_token, current_category, polarity):
    if "Gender=Masc" in current_token["morph"]:
        gender = "masc"
    elif "Gender=Fem" in current_token["morph"]:
        gender = "fem"
    else:
        gender = "neut"
    category_count[f"{gender}_{polarity.lower()}"] += 1 #uses formatting to find the key in the dictionary 'category_count' which matches the current category being counted, and updates it
    category_lists[f"{gender}_{polarity.lower()}"].append(lemma)
    current_token["morph"] += f"|{current_category[0]}={polarity}" #some categories are only checked if others are true (e.g. it only checks for concreteness if the noun is inanimate), so it's important to also update the "morph" section of each token with our manual input
    return(current_token, category_count)

def update_table_and_count(category):
    property_request = ask_for_properties(category, lemma)
    modify_morph(tkn_properties, category, property_request)

animacy = ("Animacy", "Animate", "Inanimate")
personalness = ("Personalness", "Personal", "Non-personal")
concreteness = ("Concreteness", "Concrete", "Non-concrete")

def continue_(category):
    print(f"\n\n\n\nNow counting: >> {category[0]} <<\n")
    continue_ = input("Press enter to continue... ")
    print("\n\n\n")


continue_(animacy)
for tkn_properties in relevant_tokens:
    if "Gender=Fem" in tkn_properties["morph"]:
        category_count["fem"] += 1
    elif "Gender=Masc" in tkn_properties["morph"]:
        category_count["masc"] += 1
    elif "Gender=Neut" in tkn_properties["morph"]:
        category_count["neut"] += 1


for tkn_properties in relevant_tokens:
    if "Gender=Fem" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(animacy)
    elif "Gender=Neut" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        if "Vnoun" in tkn_properties["morph"]:
            category_count["neut_vnoun"] += 1
        update_table_and_count(animacy)



continue_(personalness)

for tkn_properties in relevant_tokens:
    if "Gender=Masc" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        if "Animacy=Anim" in tkn_properties["morph"]:
            category_count["masc_animate"] += 1
            update_table_and_count(personalness)
        else:
            category_count["masc_inanimate"] += 1
    if "Gender=Fem" in tkn_properties["morph"] and "Animacy=Animate" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(personalness)
    if "Gender=Neut" in tkn_properties["morph"] and "Animacy=Animate" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(personalness)
    

continue_(concreteness)

for tkn_properties in relevant_tokens:
    if "Gender=Masc" in tkn_properties["morph"] and "Animacy=Inan" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(concreteness)
    elif "Gender=Fem" in tkn_properties["morph"] and "Animacy=Inanimate" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(concreteness)
    elif "Gender=Neut" in tkn_properties["morph"] and "Animacy=Inanimate" in tkn_properties["morph"]:
        lemma = tkn_properties["lemma"]
        update_table_and_count(concreteness)


print("\n\n\n", category_count, "\n\n\n")
print(category_lists)



print("\n\n\n\n")


def lookup():
    user_input = input("\nType a category (e.g. masc_animate) here to display lemmas from that category, or type quit() to quit:  ")
    while user_input != "quit()":
        print(category_lists[user_input])
        user_input = input("\nType a category (e.g. masc_animate) here to display lemmas from that category, or type quit() to quit:  ")

lookup()

time = datetime.datetime.now()
timestamp = f"{time.sntrftime("%m")}_{time.strftime("%b")}_{time.strftime("%H")}_{time.strftime("%M")}_{time.strftime("%S")}"

#saving the output to a file so it can be gone over and corrected if necessary
saved_output = open(f"_results_{conllu_name[:-4]}_{timestamp}.txt", "a", encoding = "utf-8")


saved_output.write(f"***Results for the \"{construction_type}\"-type set from corpus {corpus_name}***\n\n\n")
saved_output.write("Number of occurrences of each category: \n\n")

for key, value in zip(category_count.keys(), category_count.values()):
    saved_output.write(f"{key}: {value}\n\n")

saved_output.write("\n\n\n\n********************************\n\n\n\nLists of occurrences: \n\n")

for key, list in zip(category_lists.keys(), category_lists.values()):
    saved_output.write(f"{key}: {list}\n\n")

print(f"\n\nYour file is timestamped as: {timestamp}")