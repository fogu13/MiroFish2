import service, { requestWithRetry } from './index'

/**
 * Extract predictions from simulation report
 * @param {Object} data - { simulation_id, report_id }
 * @returns {Promise}
 */
export const extractPredictions = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/predictions/extract',
      method: 'post',
      data
    })
  )
}

/**
 * Get predictions for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getPredictions = (simulationId) => {
  return service({
    url: `/api/predictions/${simulationId}`,
    method: 'get'
  })
}

/**
 * List all simulations that have predictions
 * @returns {Promise}
 */
export const listPredictionSimulations = () => {
  return service({
    url: '/api/predictions/simulations',
    method: 'get'
  })
}
