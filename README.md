Similarity-Mail-Phishing

Similarity-Mail-Phishing is a project aimed at identifying, and correlating phishing emails with potential threat actors and attack techniques. This approach enhances corporate defense by improving workflows to identify phishing campaigns where certain indicators change, ensuring detection of sophisticated and targeted attacks through the integration of tools such as Tracecut, Tines, MISP, and others.

Project Goals

    Campaign Identification: Enhance workflows to detect phishing campaigns where indicators evolve, ensuring better visibility into attack patterns.
    Threat Actor Attribution: Correlate phishing campaigns with known threat actors using MISP and other threat intelligence platforms.
    Workflow Automation: Utilize tools like Tines to streamline detection processes and improve response times.
    MITRE ATT&CK Alignment: Map campaign techniques and tactics to the MITRE ATT&CK framework for structured understanding and defense.

Key Features

    MISP Integration: Custom taxonomies and correlation rules to identify campaigns effectively.
    Tracecut and Tines Automation: Automated workflows to process and track evolving phishing indicators, ensuring campaign continuity detection.
    Scalable Infrastructure: Hosted on Digital Ocean for managing robust services, including MISP and other supporting tools.
    Dynamic Detection: Capability to identify changes in campaign indicators and adapt detection mechanisms accordingly.

Project Structure

    misp/: Configuration files, custom taxonomies, and correlation rules for campaign tracking in MISP.
    automation/: Scripts and workflows to automate campaign detection and indicator tracking.
    docs/: Technical documentation on workflows and tools used.
    docker/: Configurations for deploying and testing workflows in local and production environments.
    examples/: Demonstrations of successful campaign identification and indicator evolution tracking.

Prerequisites

    MISP Server configured with Apache2 for campaign correlation and indicator tracking.
    Tines for automating workflows to monitor phishing campaigns.
    Docker Environment for local testing and streamlined deployment.
    Digital Ocean Account to deploy scalable infrastructure for analysis and workflows.

How to Contribute

Contributing to the project is straightforward! Submit a pull request or follow the guidelines in the CONTRIBUTING.md file. For bug reports or feature suggestions, use the Issues section.
