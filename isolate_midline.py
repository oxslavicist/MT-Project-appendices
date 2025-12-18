print("\n")
csv = input("Type the name of the CSV you are processing, including \".txt\": ")
print("\n")

with open(csv, encoding="utf-8") as f:
    txt = f.readlines()

info_column_present = input("Does your CSV include a column for text info (e.g. syn2020 or oral v1)? Type y for yes, n for no: ")
print("\n")

ends_in_punct = input("Does your query end in a punctuation token? Type y for yes, n for no: ")
print("\n")

def check_len(x):
    print("\n", len(x), "lines", "\n")
    no_of_lines = len(x)
    return no_of_lines

len_check_option = input("Check number of lines? Type y for yes, n for no: ")
if len_check_option == "y":
    check_len(txt)

manual_filtering = input("Turn on manual filtering? Type y for yes, n for no: ")
print("\n")

#the manual_filter() function is for dealing with larger data sets where the the search query is insufficient to weed out a large number of
#irrelevant examples. It creates a sample of relevant examples.
def manual_filter(x):
    whether_to_create_sample = input("\nLimit sample size? Type y for yes, n for no: ")
    if whether_to_create_sample == "y":
        sample_size = int(input("\nType your desired sample size: "))
    else:
        sample_size = 99999
    print("\n")
    a = 0
    hit_list = []
    miss_list = []
    construction_type = input("\nName the construction you are looking for: ")
    print("\n")
    for line in x:
        i = len(hit_list)
        if i < sample_size:
            a += 1
            spl = line.split("\";\"")
            if info_column_present == "y":
                spl1_stripped = spl[1].lstrip("\"")
                print(a, ":", f"Is the following an example of construction type: {construction_type}? Type y for yes, n for no: \n\n", "... ", spl1_stripped, ">>", spl[2], "<<", spl[3], " ...")
                prompt = input("\nAnswer: ")
                if prompt == "y":
                    hit_list.append(line)
                else:
                    miss_list.append(line)
            else:
                spl0_stripped = spl[0].lstrip("\"")
                print(a, ":", f"Is the following an example of construction type: {construction_type}? Type y for yes, n for no: \n\n", "... ", spl0_stripped, ">>", spl[1], "<<", spl[2], " ...")
                prompt = input("\nAnswer: ")
                if prompt == "y" and i < sample_size:
                    hit_list.append(line)
                else:
                    miss_list.append(line)
        else:
            continue
    print(f"{sample_size} examples collected.")

    with open(f"{csv[:-4]}_sample.txt", "a", encoding = "utf-8") as new_f: #this creates a new file only containing the relevant examples in context, so that this can be reviewed later (e.g. when deciding concreteness)
        for line in hit_list:
            new_f.write(line)

    return hit_list

print("\n\n")
if manual_filtering == "y":
    continue_ = input("Press enter to start manual filtering...")
    print("\n\n")
    txt = manual_filter(txt)
else:
    pass

continue_ = input("Press enter to isolate your examples...")


def isolate_midline(x):
    for line, i in zip(x, range(len(x))):
        if not line:
            continue
        else:
            spl = line.split("\";\"")
            if info_column_present == "y":
                midline = spl[2]
            else:
                midline = spl[1]
            if ends_in_punct == "y":
                midline = midline[:-1] #only applies when the original query ends in punctuation
            print(midline, "\n")

print("\nList of matching examples:\n\n")
isolate_midline(txt)