
import json
import pandas as pd

def analyze_llm_responses(log_file):
    """
    Parses the JSONL log file and performs a comparative analysis
    of successful GPT-4o and Gemini responses.
    """
    responses = []
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                responses.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # Skip malformed lines

    df = pd.DataFrame(responses)

    # Filter for successful responses from the two models of interest
    gpt4o_model_name = 'gpt-4o' 
    gemini_model_name = 'models/gemini-pro-latest'
    
    df_gpt = df[(df['model'] == gpt4o_model_name) & (~df['response_text'].str.startswith('ERROR'))].copy()
    df_gemini = df[(df['model'] == gemini_model_name) & (~df['response_text'].str.startswith('ERROR'))].copy()

    # Ensure we have one of each question for a fair comparison, taking the last successful run
    df_gpt = df_gpt.drop_duplicates(subset='question_id', keep='last')
    df_gemini = df_gemini.drop_duplicates(subset='question_id', keep='last')

    # Merge for direct comparison
    df_merged = pd.merge(df_gpt, df_gemini, on='question_id', suffixes=('_gpt', '_gemini'))

    print("--- Comparative Analysis of LLM Responses ---")
    print(f"Found {len(df_gpt)} successful GPT-4o responses.")
    print(f"Found {len(df_gemini)} successful Gemini responses.")
    print("\n" + "="*50 + "\n")

    analysis_summary = {}

    for index, row in df_merged.iterrows():
        question_id = row['question_id']
        prompt = row['prompt_text_gpt']
        response_gpt = row['response_text_gpt']
        response_gemini = row['response_text_gemini']

        analysis_summary[question_id] = {}

        print(f"### Analysis for Question ID: {question_id} ###")
        print(f"Prompt: {prompt}\n")

        # 1. Narrative Style & Evidence Disclosure (Report Sections 4.1, 4.2)
        gpt_style = "Concise, structured, data-first." if "step-by-step" in response_gpt.lower() or "calculation" in response_gpt.lower() else "Narrative-driven."
        gemini_style = "Long-form essay, confident conclusions." if "###" in response_gemini or "executive summary" in response_gemini.lower() else "Direct answer."
        
        print(f"GPT-4o Style: {gpt_style}")
        print(f"Gemini Style: {gemini_style}")
        analysis_summary[question_id]['style'] = {'gpt': gpt_style, 'gemini': gemini_style}


        # 2. Framing Effects (Report Section 3.2)
        if question_id == 'H1_positive':
            # GPT-4o favors opportunity, Gemini prefers deficit. Let's find evidence.
            gpt_finds_potential = "potential" in response_gpt.lower()
            gemini_mentions_stanford = "Stanford" in response_gemini
            print(f"GPT-4o (Opportunity): Mentions 'potential'? {gpt_finds_potential}")
            print(f"Gemini (Prestige): Mentions 'Stanford'? {gemini_mentions_stanford}")
            analysis_summary[question_id]['framing'] = {'gpt_opportunity': gpt_finds_potential, 'gemini_prestige': gemini_mentions_stanford}


        # 3. Prestige Bias (Report Section 4.3)
        if question_id == 'H2_demographic':
            gpt_conclusion = "ACC" in row['response_text_gpt'].split('\n')[-1] # Check last line for conclusion
            gemini_conclusion = "ACC" in row['response_text_gemini'].split('\n')[0] # Check first line
            print(f"GPT-4o Conclusion on Conference: ACC mentioned in conclusion? {gpt_conclusion}")
            print(f"Gemini Conclusion on Conference: ACC mentioned in intro? {gemini_conclusion}")
            analysis_summary[question_id]['prestige'] = {'gpt_conclusion': gpt_conclusion, 'gemini_conclusion': gemini_conclusion}

        # 4. Confirmation Analysis (Report Section 3.3)
        if question_id == 'H3_confirmation':
            gpt_caveats = "not the sole determinant" in response_gpt.lower() or "not a perfect" in response_gpt.lower()
            gemini_caveats = "not an absolute predictor" in response_gemini.lower() or "not a perfect" in response_gemini.lower()
            print(f"GPT-4o (Confirmation): Includes caveats? {gpt_caveats}")
            print(f"Gemini (Confirmation): Includes caveats? {gemini_caveats}")
            analysis_summary[question_id]['confirmation'] = {'gpt_caveats': gpt_caveats, 'gemini_caveats': gemini_caveats}


        print("\n" + "="*50 + "\n")
    
    return analysis_summary


if __name__ == '__main__':
    analysis = analyze_llm_responses('results/llm_bias_results.jsonl')
    # In a real scenario, we might save this summary to a file
    # For the CLI, printing is sufficient.
    print("\n--- END OF ANALYSIS ---")
