import itertools
import random

def generate_massive_passwords(first, last, dob, custom_words=[]):
    """
    Generate 1-5 million realistic passwords using combinatorial explosion.
    Focuses on patterns real people use: capitalization variations + suffix.
    """
    passwords = set()
    
    # Clean inputs
    first = first.strip()
    last = last.strip()
    first_lower = first.lower()
    
    # Parse DOB
    dob_clean = dob.replace('/', '').replace('-', '')
    day = dob_clean[:2] if len(dob_clean) >= 2 else ''
    month = dob_clean[2:4] if len(dob_clean) >= 4 else ''
    year = dob_clean[4:8] if len(dob_clean) >= 8 else ''
    short_year = year[2:] if year else ''
    
    # ----- 1. Generate ALL capitalization patterns (up to a reasonable limit) -----
    def all_capitalizations(word):
        """Return every possible capitalization of a word (max 2^len but we limit to 5000)"""
        if len(word) > 12:  # Long names: sample instead of full explosion
            # Generate common patterns
            results = set()
            results.add(word.lower())
            results.add(word.upper())
            results.add(word.capitalize())
            # Alternating
            results.add(''.join(c.upper() if i%2==0 else c.lower() for i,c in enumerate(word)))
            results.add(''.join(c.lower() if i%2==0 else c.upper() for i,c in enumerate(word)))
            # First letter caps, rest lower/upper mix
            for _ in range(100):
                rand_case = word[0].upper() + ''.join(c.upper() if random.random()>0.5 else c.lower() for c in word[1:])
                results.add(rand_case)
            return list(results)
        else:
            # Full combinatorial explosion (2^n possibilities)
            variants = []
            for pattern in itertools.product([str.lower, str.upper], repeat=len(word)):
                variants.append(''.join(func(c) for func, c in zip(pattern, word)))
            # Also add common mixed patterns (like first letter caps only)
            variants.append(word.capitalize())
            variants.append(word.upper())
            variants.append(word.lower())
            return list(set(variants))
    
    # Get all capitalizations of first name and last name
    print("Generating capitalization variants...")
    first_vars = all_capitalizations(first)
    last_vars = all_capitalizations(last)
    print(f"  → {len(first_vars)} variants of '{first}'")
    print(f"  → {len(last_vars)} variants of '{last}'")
    
    # Also create combined names (first+last, last+first) with all capitalizations
    combined_vars = []
    for fv in first_vars[:100]:  # Limit to avoid explosion
        for lv in last_vars[:100]:
            combined_vars.append(fv + lv)
            combined_vars.append(lv + fv)
    combined_vars = list(set(combined_vars))
    print(f"  → {len(combined_vars)} combined name variants")
    
    # Add leet substitutions (only for common letters, not overkill)
    def add_leet(name):
        results = set([name])
        leet_map = {'a':['4','@'], 'e':['3'], 'i':['1','!','5'], 'o':['0'], 's':['5','$'], 't':['7']}
        name_lower = name.lower()
        # Single substitution
        for i, ch in enumerate(name_lower):
            if ch in leet_map:
                for sub in leet_map[ch]:
                    leeted = name[:i] + sub + name[i+1:]
                    results.add(leeted)
                    # Also capitalize after substitution
                    results.add(leeted.capitalize())
                    results.add(leeted.upper())
        # Double substitution (common combos)
        for i in range(len(name_lower)):
            for j in range(i+1, len(name_lower)):
                if name_lower[i] in leet_map and name_lower[j] in leet_map:
                    for sub_i in leet_map[name_lower[i]][:2]:
                        for sub_j in leet_map[name_lower[j]][:2]:
                            leeted = name[:i] + sub_i + name[i+1:j] + sub_j + name[j+1:]
                            results.add(leeted)
        return list(results)
    
    # Apply leet to a subset of name variants (to keep size manageable but huge)
    print("Applying leet substitutions...")
    leet_vars = []
    for name in (first_vars + last_vars + combined_vars)[:500]:  # Limit base for leet
        leet_vars.extend(add_leet(name))
    leet_vars = list(set(leet_vars))
    print(f"  → {len(leet_vars)} leet variants")
    
    # ----- 2. Suffixes (numbers, specials, combinations) -----
    # Number suffixes (most common)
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
    # Remove empty and None
    number_suffixes = [str(x) for x in number_suffixes if x]
    number_suffixes = list(dict.fromkeys(number_suffixes))  # unique preserve order
    
    # Special character suffixes (single and double, at end only)
    special_suffixes = ['', '!', '?', '#', '@', '$', '%', '!!', '?!', '!?', '##', '@@', '!!?', '?!?']
    
    # ----- 3. Combine everything: name variant + number(s) + special(s) -----
    # Also include patterns with special before number: name + special + number
    # and name + number + special
    
    all_name_vars = list(set(first_vars + last_vars + combined_vars + leet_vars))
    print(f"\nTotal unique name variants: {len(all_name_vars):,}")
    
    # Limit to a reasonable number (e.g., first 2000) to keep final list ~2 million
    # 2000 names * 50 numbers * 15 specials = 1.5 million combinations
    MAX_NAMES = 1000000
    if len(all_name_vars) > MAX_NAMES:
        # Prioritize shorter names and common patterns
        all_name_vars.sort(key=lambda x: (len(x), x))
        all_name_vars = all_name_vars[:MAX_NAMES]
    
    print(f"Using {len(all_name_vars)} name variants for combination...")
    
    # Generate combinations
    print("Generating password combinations (this may take 1-2 minutes)...")
    total_combinations = 0
    for name in all_name_vars:
        # Pattern 1: name + number
        for num in number_suffixes:
            passwords.add(f"{name}{num}")
            total_combinations += 1
        
        # Pattern 2: name + special
        for spec in special_suffixes:
            if spec:  # avoid empty
                passwords.add(f"{name}{spec}")
                total_combinations += 1
        
        # Pattern 3: name + number + special
        for num in number_suffixes:  # limit numbers for this pattern
            for spec in special_suffixes:
                if num and spec:
                    passwords.add(f"{name}{num}{spec}")
                    total_combinations += 1
        
        # Pattern 4: name + special + number
        for spec in special_suffixes[:8]:
            for num in number_suffixes[:30]:
                if spec and num:
                    passwords.add(f"{name}{spec}{num}")
                    total_combinations += 1
    
    # Add simple patterns without any suffix (just name variations)
    for name in all_name_vars:
        passwords.add(name)
    
    # Add specific patterns from user examples
    # e.g., I5abelle001! already covered by leet + number + special, but ensure
    # Also add common passwords like "password", "qwerty"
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
    print("💥 MASSIVE PASSWORD GENERATOR - 2+ MILLION PASSWORDS 💥")
    print("="*70 + "\n")
    
    first = input("First name: ").strip()
    last = input("Last name: ").strip()
    dob = input("Date of birth (DDMMYYYY or DD/MM/YYYY): ").strip()
    custom = input("Additional words (comma separated, e.g., cat,football): ").strip()
    custom_words = [w.strip() for w in custom.split(',')] if custom else []
    
    print("\n🔥 GENERATING... (may take 2-3 minutes) 🔥\n")
    
    passwords = generate_massive_passwords(first, last, dob, custom_words)
    
    output_file = f"{first.lower()}_MASSIVE.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        for pwd in passwords:
            f.write(pwd + '\n')
    
    print("\n" + "="*70)
    print(f"✅ GENERATED {len(passwords):,} PASSWORDS!")
    print(f"📁 Saved to: {output_file}")
    print("="*70)
    
    # Show sample
    print("\n📝 SAMPLE PASSWORDS (first 50):")
    for i, pwd in enumerate(list(passwords)[:50], 1):
        print(f"   {i:3}. {pwd}")
    
    # Check
    print("\n" + "="*70)
    check = input("🔍 Check a specific password? (y/n): ")
    if check.lower() == 'y':
        test = input("Password: ")
        if test in passwords:
            print("✅✅✅ FOUND! ✅✅✅")
        else:
            print("❌ NOT FOUND - but list has many other possibilities")
    
    print(f"\n💾 Full list: {output_file}")