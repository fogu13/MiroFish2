import service, { requestWithRetry } from './index'

/**
 * Upload CSV feedback file
 * @param {FormData} formData - Contains file and simulation_id
 * @returns {Promise}
 */
export const uploadCsvFeedback = (formData) => {
  return requestWithRetry(() =>
    service({
      url: '/api/feedback/upload/csv',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  )
}

/**
 * Submit manual feedback entries
 * @param {Object} data - { simulation_id, entries: [...] }
 * @returns {Promise}
 */
export const submitManualFeedback = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/feedback/upload/manual',
      method: 'post',
      data
    })
  )
}

/**
 * Get feedback for a simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise}
 */
export const getFeedback = (simulationId) => {
  return service({
    url: `/api/feedback/${simulationId}`,
    method: 'get'
  })
}

/**
 * Delete a specific feedback entry
 * @param {string} simulationId - Simulation ID
 * @param {string} feedbackId - Feedback ID
 * @returns {Promise}
 */
export const deleteFeedback = (simulationId, feedbackId) => {
  return service({
    url: `/api/feedback/${simulationId}/${feedbackId}`,
    method: 'delete'
  })
}

/**
 * Map feedback entries to predictions
 * @param {Object} data - { simulation_id }
 * @returns {Promise}
 */
export const mapFeedbackToPredictions = (data) => {
  return requestWithRetry(() =>
    service({
      url: '/api/feedback/map',
      method: 'post',
      data
    })
  )
}
