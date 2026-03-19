import service, { requestWithRetry } from './index'

/**
 * Generate refinements for a simulation
 * @param {Object} data - { simulation_id }
 * @returns {Promise}
 */
export const generateRefinements = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/refinement/generate',
      method: 'post',
      data
    })
  )
}

/**
 * Get refinement set for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getRefinement = (simulationId) => {
  return service({
    url: `/api/refinement/${simulationId}`,
    method: 'get'
  })
}

/**
 * List all refinement summaries
 * @returns {Promise}
 */
export const listRefinements = () => {
  return service({
    url: '/api/refinement/list',
    method: 'get'
  })
}

/**
 * Apply refinements from one simulation to another
 * @param {Object} data - { source_simulation_id, target_simulation_id }
 * @returns {Promise}
 */
export const applyRefinements = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/refinement/apply',
      method: 'post',
      data
    })
  )
}
