import React from 'react';

// Pre-defined beginner-friendly code examples to demo in faculty review
export const CODE_EXAMPLES = {
  python_duplicate: {
    name: 'Python: Nested Loop Duplicate Check (O(n²))',
    language: 'python',
    code: `def has_duplicates(arr):
    # Inefficient O(n^2) approach using nested loops
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] == arr[j]:
                return True
    return False`
  },
  python_fibonacci: {
    name: 'Python: Naive Recursive Fibonacci (O(2ⁿ))',
    language: 'python',
    code: `def fib(n):
    # Inefficient exponential O(2^n) recursion
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)`
  },
  java_bubble_sort: {
    name: 'Java: Bubble Sort (O(n²))',
    language: 'java',
    code: `public class Sorter {
    public static void bubbleSort(int[] arr) {
        int n = arr.length;
        for (int i = 0; i < n - 1; i++) {
            for (int j = 0; j < n - i - 1; j++) {
                if (arr[j] > arr[j + 1]) {
                    int temp = arr[j];
                    arr[j] = arr[j + 1];
                    arr[j + 1] = temp;
                }
            }
        }
    }
}`
  },
  cpp_already_optimal: {
    name: 'C++: Hash Map Frequency Counter (Already O(n))',
    language: 'cpp',
    code: `#include <vector>
#include <unordered_map>

bool hasDuplicate(const std::vector<int>& nums) {
    std::unordered_map<int, bool> seen;
    for (int num : nums) {
        if (seen[num]) return true;
        seen[num] = true;
    }
    return false;
}`
  },
  javascript_pairs: {
    name: 'JavaScript: Find Pair with Sum (O(n²))',
    language: 'javascript',
    code: `function findPairWithSum(nums, target) {
    // Brute force pair check
    for (let i = 0; i < nums.length; i++) {
        for (let j = i + 1; j < nums.length; j++) {
            if (nums[i] + nums[j] === target) {
                return [nums[i], nums[j]];
            }
        }
    }
    return null;
}`
  }
};

const MAX_CHAR_LIMIT = 8000;

function CodeInput({
  code,
  setCode,
  language,
  setLanguage,
  onAnalyze,
  onClear,
  loading
}) {
  const charCount = code.length;
  const isOverLimit = charCount > MAX_CHAR_LIMIT;

  const handleExampleChange = (e) => {
    const selectedKey = e.target.value;
    if (selectedKey && CODE_EXAMPLES[selectedKey]) {
      const example = CODE_EXAMPLES[selectedKey];
      setLanguage(example.language);
      setCode(example.code);
    }
  };

  return (
    <div className="card input-card">
      <div className="input-toolbar">
        <div className="toolbar-group">
          <label htmlFor="language-select" className="input-label">
            Language:
          </label>
          <select
            id="language-select"
            className="select-control"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            disabled={loading}
          >
            <option value="python">Python</option>
            <option value="java">Java</option>
            <option value="c">C</option>
            <option value="cpp">C++</option>
            <option value="javascript">JavaScript</option>
          </select>
        </div>

        <div className="toolbar-group">
          <label htmlFor="example-select" className="input-label">
            Load Example:
          </label>
          <select
            id="example-select"
            className="select-control"
            defaultValue=""
            onChange={handleExampleChange}
            disabled={loading}
          >
            <option value="" disabled>
              -- Select Sample Code --
            </option>
            {Object.entries(CODE_EXAMPLES).map(([key, ex]) => (
              <option key={key} value={key}>
                {ex.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="editor-wrapper">
        <textarea
          className={`code-textarea ${isOverLimit ? 'textarea-error' : ''}`}
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder={`// Paste your ${language} code here...\n// Or choose an example from 'Load Example' above.`}
          rows={12}
          disabled={loading}
          spellCheck="false"
        />
      </div>

      <div className="input-footer">
        <div className="char-counter">
          <span className={isOverLimit ? 'char-limit-exceeded' : ''}>
            {charCount.toLocaleString()}
          </span>
          <span className="char-total"> / {MAX_CHAR_LIMIT.toLocaleString()} chars</span>
          {isOverLimit && (
            <span className="char-warning"> (Exceeds 8,000 character maximum limit)</span>
          )}
        </div>

        <div className="button-group">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onClear}
            disabled={loading || (!code && !charCount)}
          >
            Clear
          </button>
          <button
            type="button"
            className="btn btn-primary"
            onClick={onAnalyze}
            disabled={loading || !code.trim() || isOverLimit}
          >
            {loading ? (
              <span className="spinner-text">
                <span className="spinner-dot" /> Analysing...
              </span>
            ) : (
              'Analyse Code'
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export default CodeInput;
