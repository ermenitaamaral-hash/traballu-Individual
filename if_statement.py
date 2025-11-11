# mini_cfg_checker.py

import re

# === TOKEN DEFINITIONS ===
token_spec = [
    ('IF',        r'if'),
    ('LPAREN',    r'\('),
    ('RPAREN',    r'\)'),
    ('LBRACE',    r'\{'),
    ('RBRACE',    r'\}'),
    ('EQ',        r'=='),
    ('ASSIGN',    r'='),
    ('NUMBER',    r'\d+'),
    ('IDENTIFIER', r'[a-zA-Z_]\w*'),
    ('SEMICOLON', r';'),
    ('SKIP',      r'[ \t\n]+'),
    ('MISMATCH',  r'.'),
]

token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_spec)

# === LEXER ===
def lexer(code):
    tokens = []
    for match in re.finditer(token_regex, code):
        kind = match.lastgroup
        value = match.group()
        if kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise SyntaxError(f"Unexpected character: {value}")
        elif kind in ('NUMBER', 'IDENTIFIER'):
            tokens.append(f"[{kind}:{value}]")
        else:
            tokens.append(f"[{kind}]")
    return tokens

# === SYNTAX CHECK (CFG-BASED) ===
def check_syntax(code):
    errors = []
    
    # Check for required components
    if "if" not in code:
        errors.append("Missing keyword 'if'")
    if "(" not in code:
        errors.append("LPAREN '(' is missing")
    if ")" not in code:
        errors.append("RPAREN ')' is missing")
    if "{" not in code:
        errors.append("LBRACE '{' is missing")
    if "}" not in code:
        errors.append("RBRACE '}' is missing")
    if "==" not in code:
        errors.append("Equality operator '==' is missing")
    if "=" not in code:
        errors.append("Assignment operator '=' is missing")
    if ";" not in code:
        errors.append("Semicolon ';' is missing")
    
    return errors

# === IMPROVED PATTERN MATCHING ===
def check_cfg_pattern(tokens):
    """Check if tokens match the CFG pattern for if statement"""
    token_sequence = ' '.join(tokens)
    
    # Expected pattern for: if (x==15){y=15;}
    expected_pattern = [
        '[IF]', '[LPAREN]', '[IDENTIFIER:', '[EQ]', '[NUMBER:', '[RPAREN]', 
        '[LBRACE]', '[IDENTIFIER:', '[ASSIGN]', '[NUMBER:', '[SEMICOLON]', '[RBRACE]'
    ]
    
    # More flexible pattern matching
    if len(tokens) != 12:
        return False, f"Expected 12 tokens, got {len(tokens)}"
    
    # Check each token type matches expected pattern
    for i, (token, expected) in enumerate(zip(tokens, expected_pattern)):
        if not token.startswith(expected.split(':')[0]):
            return False, f"Token {i+1}: expected {expected}, got {token}"
    
    return True, "Pattern matches"

# === ENHANCED VALIDATION ===
def validate_structure(tokens):
    """Enhanced validation of the if statement structure"""
    try:
        # Convert tokens to a string for easier parsing
        token_str = ' '.join(tokens)
        
        # Extract values from tokens
        condition_var = None
        condition_val = None
        assign_var = None
        assign_val = None
        
        for token in tokens:
            if token.startswith('[IDENTIFIER:'):
                if condition_var is None:
                    condition_var = token.split(':')[1].rstrip(']')
                else:
                    assign_var = token.split(':')[1].rstrip(']')
            elif token.startswith('[NUMBER:'):
                if condition_val is None:
                    condition_val = token.split(':')[1].rstrip(']')
                else:
                    assign_val = token.split(':')[1].rstrip(']')
        
        # Validate we have all required components
        if not all([condition_var, condition_val, assign_var, assign_val]):
            return False, "Missing required identifiers or numbers"
            
        return True, f"Valid structure: if ({condition_var}=={condition_val}){{{assign_var}={assign_val};}}"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"

# === MAIN ===
def main():
    # Test with your specific example
    user_input = "if (x==15){y=15;}"
    
    print(f"Testing code: {user_input}")
    
    try:
        tokens = lexer(user_input)
        print("\nLexer Output (tokens):")
        print(' '.join(tokens))

        # Check basic syntax
        errors = check_syntax(user_input)

        if not errors:
            print("\n✅ Basic syntax check passed!")
            
            # Check CFG pattern
            pattern_match, pattern_msg = check_cfg_pattern(tokens)
            
            if pattern_match:
                print("✅ CFG pattern check passed!")
                
                # Enhanced validation
                structure_valid, structure_msg = validate_structure(tokens)
                if structure_valid:
                    print(f"✅ {structure_msg}")
                else:
                    print(f"❌ Structure error: {structure_msg}")
            else:
                print(f"❌ CFG Pattern Error: {pattern_msg}")
                
                # Show what we expected vs what we got
                print("\nExpected token sequence:")
                expected = ['[IF]', '[LPAREN]', '[IDENTIFIER:x]', '[EQ]', '[NUMBER:15]', 
                           '[RPAREN]', '[LBRACE]', '[IDENTIFIER:y]', '[ASSIGN]', 
                           '[NUMBER:15]', '[SEMICOLON]', '[RBRACE]']
                print(' '.join(expected))
                
                print("\nActual token sequence:")
                print(' '.join(tokens))
        else:
            print("\n❌ Syntax Error(s) Detected:")
            for e in errors:
                print(" -", e)

    except SyntaxError as e:
        print("\n❌ Lexer Error:", e)

# === ADDITIONAL TEST CASES ===
def run_test_cases():
    """Test various if statement formats"""
    test_cases = [
        "if (x==15){y=15;}",      # Your example - should pass
        "if(x==10){z=20;}",       # No spaces - should pass  
        "if ( count == 5 ) { result = 100 ; }",  # With spaces - should pass
        "if (x==15){y=15}",       # Missing semicolon - should fail
        "if x==15){y=15;}",       # Missing parenthesis - should fail
        "if (x=15){y=15;}",       # Assignment instead of equality - should fail
        "if (x==15){y=15;",       # Missing closing brace - should fail
    ]
    
    print("\n" + "="*50)
    print("RUNNING TEST CASES")
    print("="*50)
    
    for i, test_code in enumerate(test_cases, 1):
        print(f"\nTest Case {i}: {test_code}")
        try:
            tokens = lexer(test_code)
            errors = check_syntax(test_code)
            
            if errors:
                print("   ❌ FAILED - Syntax errors")
                for e in errors:
                    print(f"      - {e}")
            else:
                pattern_match, pattern_msg = check_cfg_pattern(tokens)
                if pattern_match:
                    print("   ✅ PASSED - All checks")
                else:
                    print(f"   ❌ FAILED - {pattern_msg}")
        except SyntaxError as e:
            print(f"   ❌ FAILED - Lexer error: {e}")

if __name__ == "__main__":
    main()
    run_test_cases()