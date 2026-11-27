/**
 * Frontend API Service
 * Handles communication with the backend /api/analyze endpoint.
 *
 * During Phase 2, if the backend server is not running yet,
 * it provides a realistic fallback mock so you can visually test all UI states.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

/**
 * Mock responses for local UI testing in Phase 2 before the Flask backend is started.
 */
function getMockAnalysis(language, code) {
  const isOptimal = code.includes('unordered_map') || code.includes('set()');

  if (isOptimal) {
    return {
      summary: `This ${language} implementation uses an efficient lookup structure to process elements in linear time.`,
      time_complexity: {
        notation: 'O(n)',
        reasoning: 'The collection is traversed once with average O(1) element insertions and lookups.'
      },
      space_complexity: {
        notation: 'O(n)',
        reasoning: 'An auxiliary hash table or set stores up to n distinct elements.'
      },
      inefficiencies: [],
      optimized_code: code,
      optimized_time_complexity: {
        notation: 'O(n)',
        reasoning: 'No further asymptotic improvement possible for general inputs.'
      },
      optimized_space_complexity: {
        notation: 'O(n)',
        reasoning: 'Auxiliary memory is required to maintain O(n) execution time.'
      },
      optimization_explanation: [
        'The current implementation is already asymptotically optimal for general input cases.',
        'No algorithmic changes are needed.'
      ],
      already_optimal: true,
      assumptions: ['Input elements are valid and fit within memory.'],
      confidence: 'high',
      disclaimer: 'AI-generated complexity analysis may be an estimate and should be verified, especially for complex code.'
    };
  }

  // Standard inefficient nested-loop mock
  return {
    summary: `This ${language} function searches through the data using nested loops to compare pairs of elements.`,
    time_complexity: {
      notation: 'O(n²)',
      reasoning: 'The outer loop runs n times and the inner loop runs approximately n/2 times on average, leading to n*(n-1)/2 total comparisons.'
    },
    space_complexity: {
      notation: 'O(1)',
      reasoning: 'Only a few loop counter variables are maintained in memory; no auxiliary data structures are allocated.'
    },
    inefficiencies: [
      'Repeatedly compares every pair of elements using nested iterations.',
      'Quadratic time complexity causes severe slowdowns on large inputs.'
    ],
    optimized_code:
      language === 'python'
        ? `def has_duplicates(arr):
    # Optimised O(n) approach using a hash set for instant lookups
    seen = set()
    for item in arr:
        if item in seen:
            return True
        seen.add(item)
    return False`
        : language === 'javascript'
        ? `function findPairWithSum(nums, target) {
    // Optimised O(n) approach using a Set
    const seen = new Set();
    for (const num of nums) {
        const complement = target - num;
        if (seen.has(complement)) {
            return [complement, num];
        }
        seen.add(num);
    }
    return null;
}`
        : `// Optimised version using a Hash Set / Hash Map
// Replaces nested comparisons with O(1) lookups.
// Complexity reduced from O(n²) to O(n).`,
    optimized_time_complexity: {
      notation: 'O(n)',
      reasoning: 'Traverses the data once. Set insertions and lookups take O(1) time on average.'
    },
    optimized_space_complexity: {
      notation: 'O(n)',
      reasoning: 'A hash set is created to store up to n elements, trading space for a drastic reduction in time.'
    },
    optimization_explanation: [
      'Replaced the quadratic nested loops with a single pass using a hash set.',
      'Achieved a classic time-space trade-off: uses O(n) memory to reduce time from O(n²) to O(n).',
      'Preserves original function signature and return values.'
    ],
    already_optimal: false,
    assumptions: ['Input elements are hashable and order does not need to be mutated.'],
    confidence: 'high',
    disclaimer: 'AI-generated complexity analysis may be an estimate and should be verified, especially for complex code.'
  };
}

/**
 * Send code to the backend for analysis.
 * If backend is offline (during Phase 2), falls back to realistic mock data.
 */
export async function analyzeCode(language, code) {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 12000);

    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ language, code }),
      signal: controller.signal
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(
        errorData.error?.message || `Server responded with HTTP ${response.status}`
      );
    }

    const data = await response.json();
    return data.result;
  } catch (err) {
    // If backend is not running yet (Phase 2), simulate response for frontend verification
    if (
      err.name === 'AbortError' ||
      err.message.includes('Failed to fetch') ||
      err.message.includes('NetworkError') ||
      err.message.includes('Load failed')
    ) {
      console.warn('Backend not running yet. Using Phase 2 mock simulation for UI testing.');
      await new Promise((resolve) => setTimeout(resolve, 800)); // simulate brief AI latency
      return getMockAnalysis(language, code);
    }
    throw err;
  }
}
