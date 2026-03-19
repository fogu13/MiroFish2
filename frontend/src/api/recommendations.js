import service, { requestWithRetry } from './index'

/**
 * Generate recommendations for a simulation
 * @param {Object} data - { simulation_id }
 * @returns {Promise}
 */
export const generateRecommendations = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/recommendations/generate',
      method: 'post',
      data
    })
  )
}

/**
 * Get recommendations for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getRecommendations = (simulationId) => {
  return service({
    url: `/api/recommendations/${simulationId}`,
    method: 'get'
  })
}

/**
 * Run ethical review for a simulation's recommendations
 * @param {Object} data - { simulation_id }
 * @returns {Promise}
 */
export const runEthicalReview = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/recommendations/ethical-review',
      method: 'post',
      data
    })
  )
}

/**
 * Get ethical review for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getEthicalReview = (simulationId) => {
  return service({
    url: `/api/recommendations/${simulationId}/ethical-review`,
    method: 'get'
  })
}
