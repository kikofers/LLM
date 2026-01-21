from typing import Dict, List, Set, Tuple, Any, Union


def _extract_strings_from_json(parsed_obj: Union[List[Any], dict, str]) -> List[str]:
    if isinstance(parsed_obj, str):
        return [parsed_obj]
    
    if isinstance(parsed_obj, dict):
        if "words" in parsed_obj:
            words = parsed_obj["words"]
            if isinstance(words, list):
                return [w for w in words if isinstance(w, str)]
        return []
    
    if isinstance(parsed_obj, list):
        result = []
        for item in parsed_obj:
            if isinstance(item, str):
                result.append(item)
            elif isinstance(item, dict):
                if "word" in item:
                    w = item["word"]
                    if isinstance(w, str):
                        result.append(w)
                elif "text" in item:
                    w = item["text"]
                    if isinstance(w, str):
                        result.append(w)
        return result
    
    return []


def evaluate_anagrams(
    predicted_words: Union[List[str], List[Dict[str, Any]]],
    sig: str,
    solutions: List[str],
) -> Tuple[int, int, float, float, Dict[str, Any]]:
    
    if predicted_words and isinstance(predicted_words[0], dict):
        predicted_words = _extract_strings_from_json(predicted_words)
    
    if not solutions:
        return 0, 0, 0.0, 0.0, {
            "n_pred": 0,
            "n_correct": 0,
            "n_solutions": 0,
            "precision": 0.0,
            "recall": 0.0,
            "invalid_signature_count": 0,
            "duplicates_dropped": 0,
            "unknown_words": 0,
        }
    
    normalized_preds = set()
    invalid_count = 0
    unknown_count = 0
    solution_set = set(w.lower() for w in solutions)
    
    for word in predicted_words:
        if not isinstance(word, str):
            continue
        w = word.lower().strip()
        
        if sorted(w) != list(sig):
            invalid_count += 1
            continue
        
        normalized_preds.add(w)
    
    duplicates_dropped = len(predicted_words) - invalid_count - len(normalized_preds)
    
    n_correct = len(normalized_preds & solution_set)
    
    unknown_count = len(normalized_preds - solution_set)
    
    n_pred = len(normalized_preds)
    n_solutions = len(solutions)
    
    precision = n_correct / n_pred if n_pred > 0 else 0.0
    recall = n_correct / n_solutions if n_solutions > 0 else 0.0
    
    diagnostics = {
        "n_pred": n_pred,
        "n_correct": n_correct,
        "n_solutions": n_solutions,
        "precision": precision,
        "recall": recall,
        "invalid_signature_count": invalid_count,
        "duplicates_dropped": duplicates_dropped,
        "unknown_words": unknown_count,
    }
    
    return n_pred, n_correct, precision, recall, diagnostics

