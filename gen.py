import itertools
import random

def generate_massive_passwords(first, last, dob, custom_words=[]):
    passwords = set()
    
    first = first.strip()
    last = last.strip()
    first_lower = first.lower()
    
    # parse birthday
    dob_clean = dob.replace('/', '').replace('-', '')
    day = dob_clean[:2] if len(dob_clean) >= 2 else ''
    month = dob_clean[2:4] if len(dob_clean) >= 4 else ''
    year = dob_clean[4:8] if len(dob_clean) >= 8 else ''
    short_year = year[2:] if year else ''
    
    # make every possible uppercase/lowercase combo
    def all_capitalizations(word):
        if len(word) > 12:
            results = set()
            results.add(word.lower())
            results.add(word.upper())
            results.add(word.capitalize())
            results.add(''.join(c.upper() if i%2==0 else c.lower() for i,c in enumerate(word)))
            results.add(''.join(c.lower() if i%2==0 else c.upper() for i,c in enumerate(word)))
            for _ in range(100):
                rand_case = word[0].upper() + ''.join(c.upper() if random.random()>0.5 else c.lower() for c in word[1:])
                results.add(rand_case)
            return list(results)
        else:
            variants = []
            for pattern in itertools.product([str.lower, str.upper], repeat=len(word)):
                variants.append(''.join(func(c) for func, c in zip(pattern, word)))
            variants.append(word.capitalize())
            variants.append(word.upper())
            variants.append(word.lower())
            return list(set(variants))
    
    print("Generating capitalization variants...")
    first_vars = all_capitalizations(first)
    last_vars = all_capitalizations(last)
    print(f"  → {len(first_vars)} variants of '{first}'")
    print(f"  → {len(last_vars)} variants of '{last}'")
    
    # smash first and last together
    combined_vars = []
    for fv in first_vars[:100]:
        for lv in last_vars[:100]:
            combined_vars.append(fv + lv)
            combined_vars.append(lv + fv)
    combined_vars = list(set(combined_vars))
    print(f"  → {len(combined_vars)} combined name variants")
    
    # leet speak stuff
    def add_leet(name):
        results = set([name])
        leet_map = {'a':['4','@'], 'e':['3'], 'i':['1','!','5'], 'o':['0'], 's':['5','$'], 't':['7']}
        name_lower = name.lower()
        
        for i, ch in enumerate(name_lower):
            if ch in leet_map:
                for sub in leet_map[ch]:
                    leeted = name[:i] + sub + name[i+1:]
                    results.add(leeted)
                    results.add(leeted.capitalize())
                    results.add(leeted.upper())
        
        for i in range(len(name_lower)):
            for j in range(i+1, len(name_lower)):
                if name_lower[i] in leet_map and name_lower[j] in leet_map:
                    for sub_i in leet_map[name_lower[i]][:2]:
                        for sub_j in leet_map[name_lower[j]][:2]:
                            leeted = name[:i] + sub_i + name[i+1:j] + sub_j + name[j+1:]
                            results.add(leeted)
        return list(results)
    
    print("Applying leet substitutions...")
    leet_vars = []
    for name in (first_vars + last_vars + combined_vars)[:500]:
        leet_vars.extend(add_leet(name))
    leet_vars = list(set(leet_vars))
    print(f"  → {len(leet_vars)} leet variants")
    
    # numbers to tack on the end
    number_suffixes = [
        '', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
        '01', '02', '03', '04', '05', '06', '07', '08', '09', '10',
        '11', '12', '13', '21', '22', '23', '69', '420',
        '123', '1234', '12345', '001', '007', '000', '111', '222', '333', '777', '888', '999',
        year, short_year, day, month,
        f"{day}{month}", f"{month}{day}", f"{day}{short_year}", f"{month}{short_year}",
        f"{day}{month}{short_year}", f"{month}{day}{short_year}",
        f"{year}", f"{year[2:4]}" if len(year)>=4 else ''
    ]
    number_suffixes = [str(x) for x in number_suffixes if x]
    number_suffixes = list(dict.fromkeys(number_suffixes))
    
    # special chars to tack on
    special_suffixes = ['', '!', '?', '#', '@', '$', '%', '!!', '?!', '!?', '##', '@@', '!!?', '?!?']
    
    # bring it all together
    all_name_vars = list(set(first_vars + last_vars + combined_vars + leet_vars))
    print(f"\nTotal unique name variants: {len(all_name_vars):,}")
    
    MAX_NAMES = 1000000
    if len(all_name_vars) > MAX_NAMES:
        all_name_vars.sort(key=lambda x: (len(x), x))
        all_name_vars = all_name_vars[:MAX_NAMES]
    
    print(f"Using {len(all_name_vars)} name variants for combination...")
    
    # generate everything
    print("Generating password combinations (this may take 1-2 minutes)...")
    total_combinations = 0
    
    for name in all_name_vars:
        # name + number
        for num in number_suffixes:
            passwords.add(f"{name}{num}")
            total_combinations += 1
        
        # name + special
        for spec in special_suffixes:
            if spec:
                passwords.add(f"{name}{spec}")
                total_combinations += 1
        
        # name + number + special
        for num in number_suffixes:
            for spec in special_suffixes:
                if num and spec:
                    passwords.add(f"{name}{num}{spec}")
                    total_combinations += 1
        
        # name + special + number
        for spec in special_suffixes[:8]:
            for num in number_suffixes[:30]:
                if spec and num:
                    passwords.add(f"{name}{spec}{num}")
                    total_combinations += 1
    
    # add names by themselves
    for name in all_name_vars:
        passwords.add(name)
    
    # a few common ones just in case
    common_extra = [
        'password', 'password123', 'qwerty', 'qwerty123', 'admin', 'letmein',
        f"{first}{year}", f"{first}{short_year}", f"{first}{day}{month}",
        f"{first}{day}{month}!", f"{first}!{day}{month}",
        f"{first}123!", f"{first}!123", f"{first}123"
    ]
    passwords.update(common_extra)
    
    return sorted(passwords)


if __name__ == "__main__":
    print("\n" + "="*70)
    print("MASSIVE PASSWORD GENERATOR")
    print("="*70 + "\n")
    
    first = input("First name: ")
    last = input("Last name: ")
    dob = input("Date of birth (DDMMYYYY or DD/MM/YYYY): ")
    custom = input("Additional words (comma separated): ")
    custom_words = [w.strip() for w in custom.split(',')] if custom else []
    
    print("\nGenerating...\n")
    
    passwords = generate_massive_passwords(first, last, dob, custom_words)
    
    output_file = f"{first.lower()}_MASSIVE.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        for pwd in passwords:
            f.write(pwd + '\n')
    
    print("\n" + "="*70)
    print(f"Generated {len(passwords):,} passwords")
    print(f"Saved to: {output_file}")
    print("="*70)
    
    print("\nFirst 50 passwords:")
    for i, pwd in enumerate(list(passwords)[:50], 1):
        print(f"   {i:3}. {pwd}")
    
    print("\n" + "="*70)
    check = input("Check a specific password? (y/n): ")
    if check.lower() == 'y':
        test = input("Password: ")
        if test in passwords:
            print("Found it!")
        else:
            print("Not in the list")
    
    print(f"\nFull list: {output_file}")