# Week 4: Generative AI Application Deployment and Monitoring

[Live Session](Week%204%20Generative%20AI%20Application%20Deployment%20and%20Mo/Live%20Session%20256c387961098007b2f6fe2f500d9ef7.md)

## **Introduction to Batch Deployment**

Batch deployment involves processing data in bulk at scheduled intervals rather than in real-time. It is useful for tasks like nightly updates or periodic analyses, where immediate processing is optional. This method allows for efficient handling of large datasets, but can introduce delays in data processing and model updates.

### Batch Deployment

- Batch processing generates predictions on a regular schedule and writes the results out to persistent storage to be consumed downstream (i.e. ad-hoc BI).
- Batch deployment is the simplest deployment strategy.
- Ideal for cases when:
    - Immediate predictions is not necessary
    - Predictions can be made in batch fashion
    - Number/volume of (new) records/observations to predict is large
    - Pace at which input/records change or is received is > 30 mins

b

Scope:  genai_training_labuser11325378_1756818730
Key for Token: depl_demo_token
Key for Host: depl_demo_host