const STEPS = ['Delivery', 'Pay', 'Done']

// Where the buyer is on the way to paying
const Steps = ({ current }) => (
  <ol className="steps" aria-label="Checkout steps">
    {STEPS.map((step, index) => <li key={step} aria-current={index + 1 === current ? 'step' : undefined}>{step}</li>)}
  </ol>
)

export const StepTitle = ({ number, children }) => (
  <h2 className="h5 step-title"><span aria-hidden="true">{number}</span>{children}</h2>
)

export default Steps
