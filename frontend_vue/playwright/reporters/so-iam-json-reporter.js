import fs from 'node:fs'
import path from 'node:path'

export default class SoIamJsonReporter {
  constructor(options = {}) {
    this.outputFile = options.outputFile || 'test-results/so-iam-report.json'
    this.results = []
  }

  onTestEnd(test, result) {
    this.results.push({
      title: test.title,
      file: test.location?.file,
      line: test.location?.line,
      status: result.status,
      durationMs: result.duration,
      errors: result.errors.map(error => error.message || String(error)),
      attachments: result.attachments.map(item => ({ name: item.name, contentType: item.contentType, path: item.path })),
    })
  }

  onEnd() {
    const summary = this.results.reduce((acc, item) => {
      acc[item.status] = (acc[item.status] || 0) + 1
      return acc
    }, {})
    const output = {
      project: 'SO_IAM_OS',
      generatedAt: new Date().toISOString(),
      summary,
      total: this.results.length,
      results: this.results,
    }
    fs.mkdirSync(path.dirname(this.outputFile), { recursive: true })
    fs.writeFileSync(this.outputFile, JSON.stringify(output, null, 2), 'utf8')
  }
}
