import service, { requestWithRetry } from './index'

/**
 * Run calibration for a simulation
 * @param {Object} data - { simulation_id }
 * @returns {Promise}
 */
export const runCalibration = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/calibration/run',
      method: 'post',
      data
    })
  )
}

/**
 * Get calibration results for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getCalibrationResults = (simulationId) => {
  return service({
    url: `/api/calibration/${simulationId}/results`,
    method: 'get'
  })
}

/**
 * Get calibration summary for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getCalibrationSummary = (simulationId) => {
  return service({
    url: `/api/calibration/${simulationId}/summary`,
    method: 'get'
  })
}

/**
 * List all simulations that have been calibrated
 * @returns {Promise}
 */
export const listCalibratedSimulations = () => {
  return service({
    url: '/api/calibration/simulations',
    method: 'get'
  })
}
