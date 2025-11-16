# Law Firm CRM - Data Engineering

This repository contains data engineering pipelines and tools for processing legal case data from various court systems, with a focus on Broward County, Florida. The project implements a modern data lakehouse architecture using Apache Spark, Delta Lake, and Azure services.

## Project Structure

### Core Components

- **Python Pipelines/**: Jupyter notebooks for data extraction, transformation, and loading (ETL)
- **pymodules/**: Custom Python modules for data processing and API integrations
- **schemas/**: JSON schema definitions for data validation
- **csvsource/**: Raw CSV data files organized by jurisdiction
- **azure ai search/**: Azure AI Search configuration files and indexes

### Data Sources

- **Broward County Clerk API**: Real-time case data extraction
- **Court Records**: Case filings, dispositions, charges, and party information
- **Legal Document Processing**: Integration with e-filing systems (EFME)

### Technology Stack

- **Python**: Primary programming language
- **Apache Spark**: Large-scale distributed data processing
- **Delta Lake**: ACID transactions and data versioning
- **Azure Data Lake**: Cloud storage and compute
- **Jupyter Notebooks**: Interactive data analysis and pipeline development
- **Azure AI Search**: Document indexing and search capabilities

## Python Pipelines Documentation

### ETL Pipelines (Data Ingestion)

#### 1. `broward.api.etl.cases.pipeline.ipynb`

**Purpose**: Primary ETL pipeline for extracting case data from Broward County Clerk API

**Features**:

- Monthly data extraction for 2024 felony cases
- Pagination handling for large datasets
- Error handling and retry logic
- Data validation and cleaning

**Key Processes**:

- ETL 1: Ingest closed cases by month and disposition
- ETL 2: Extract case charges for each case
- ETL 3: Extract case events and hearings
- ETL 4: Extract case dispositions and outcomes
- ETL 5: Extract party information and attorney details

**Dependencies**: `pymodules.ClerkSource`

**Execution Order**: Run cells sequentially, starting with ETL 1 for base case data

#### 2. `broward.api.etl.events.pipelines.ipynb`

**Purpose**: Specialized pipeline for extracting and processing case events

**Features**:

- Event-specific data extraction
- Timeline analysis capabilities
- Event categorization and standardization
- Court hearing and motion tracking

**Dependencies**: Requires case data from `broward.api.etl.cases.pipeline.ipynb`

#### 3. `broward.api.etl.parties.pipeline.ipynb`

**Purpose**: Extract and process party information including attorneys

**Features**:

- Party role identification (defendant, plaintiff, etc.)
- Attorney information extraction and parsing
- Bar number validation and lead attorney identification
- Public defender classification
- Attorney contact information processing

**Data Processing**:

- Parses complex attorney JSON structures
- Handles multiple attorneys per case
- Validates bar numbers and roles

### Analytics and Processing Pipelines

#### 4. `broward.cases.analysis.pipelines.ipynb`

**Purpose**: Comprehensive case data analysis using Apache Spark and Delta Lake

**Architecture**: Implements medallion architecture (Bronze-Silver-Gold)

**Phases**:

- **Phase 1 - Bronze Ingestion**:
  - Load CSV files into Spark DataFrames
  - Data cleansing and standardization
  - Delta table creation in bronze layer
  - Attorney data normalization

**Features**:

- Apache Spark session configuration with Delta Lake
- Automated data quality checks
- Helper functions for data transformation
- Date parsing and validation
- Null value standardization

**Dependencies**: `pymodules.CaseDeltaLake`

**Configuration Requirements**:

- Hadoop environment setup
- Azure Data Lake connection strings
- Delta Lake package dependencies

#### 5. `broward.delta.events.analysis.bronze.ipynb`

**Purpose**: Advanced event analytics for judicial outcome prediction

**Analytical Goals**:

- Favorable disposition rate analysis by judge and charge type
- Event pattern recognition within 180-day pre-disposition windows
- Token and bigram analysis for event sequences
- Judge-specific case outcome patterns

**Key Outputs**:

- `rates_by_judge_charge`: Favorable outcome rates by judge and offense
- `tokens_by_judge_charge_topK`: Top event tokens with statistical lift
- `bigrams_by_judge_charge_topK`: Sequential event pattern analysis

**Methodology**:

- Statistical lift calculation for event patterns
- Time-window based event correlation
- Judge performance benchmarking

#### 6. `broward.delta.attorney.analysis.bronze.ipynb`

**Purpose**: Attorney performance and case outcome analysis

**Features**:

- Attorney success rate calculations
- Case outcome correlation with attorney experience
- Practice area specialization analysis
- Public defender vs. private attorney comparison

**Metrics Generated**:

- Win/loss ratios by attorney
- Average case duration by counsel
- Charge reduction success rates

#### 7. `broward.delta.judge.analysis.bronze.ipynb`

**Purpose**: Judicial decision pattern analysis

**Features**:

- Judge-specific sentencing patterns
- Case disposition trends by judge
- Comparative judicial analytics
- Sentencing consistency analysis

**Applications**:

- Judicial performance evaluation
- Case assignment optimization
- Sentencing guideline compliance

### E-Filing Integration

#### 8. `efile.efme.api.ipynb`

**Purpose**: Integration with Electronic Filing Management Enterprise (EFME) system

**Features**:

- API authentication and signature generation
- Document package creation and submission
- Filing status tracking and validation
- Multi-part form data handling

**API Requirements**:

- API-KEY authentication
- Timestamp-based signature generation
- Attorney ID association
- Document type validation

**Supported Operations**:

- Document upload and validation
- Filing fee calculation
- Court scheduling integration
- Electronic service of process

## Data Architecture

### Medallion Architecture Implementation

**Bronze Layer (Raw Data)**:

- Direct API ingestion with minimal transformation
- Data lake storage in Delta format
- Full audit trail preservation
- Schema evolution support

**Silver Layer (Cleansed Data)**:

- Data quality validation and standardization
- Schema enforcement and validation
- Duplicate removal and deduplication
- Business rule application

**Gold Layer (Analytics-Ready)**:

- Aggregated metrics and KPIs
- Business intelligence datasets
- ML feature stores
- Reporting and dashboard feeds

### Key Data Entities

1. **Cases**: Core case information including filing dates, case types, and judicial assignments
2. **Charges**: Criminal charges with offense codes, degrees, and statutory descriptions
3. **Dispositions**: Case outcomes including pleas, sentences, and final judgments
4. **Events**: Court proceedings, hearings, motions, and administrative actions
5. **Parties**: Defendants, plaintiffs, attorneys, and other case participants
6. **Documents**: Court filings, orders, and legal documents

### Data Quality Framework

- **Validation Rules**: Schema compliance and business rule validation
- **Completeness Checks**: Missing data identification and handling
- **Consistency Verification**: Cross-entity relationship validation
- **Accuracy Monitoring**: Data drift detection and anomaly identification

## Environment Setup

### Prerequisites

- Python 3.8+
- Apache Spark 3.x with Delta Lake support
- Jupyter Notebook environment
- Azure account with Data Lake storage
- Broward County Clerk API access

### Required Environment Variables

```bash
# API Configuration
BROWARD_CLERK_APIKEY=<your_api_key>
BROWARD_CLERK_URL=<clerk_api_endpoint>

# Azure Configuration
AZURE_DATALAKE_ACCOUNT_NAME=<storage_account>
AZURE_DATALAKE_ACCOUNT_KEY=<access_key>
AZURE_BLOB_ACCOUNT_NAME=<blob_storage_account>
AZURE_BLOB_ACCOUNT_KEY=<blob_access_key>

# Database Configuration
LOCAL_DELTA_BRONZE_DB=<bronze_database_name>
LOCAL_DELTA_SILVER_DB=<silver_database_name>

# Hadoop Configuration
HADOOP_HOME=C:\hadoop\hadoop-3.4.0
```

### Installation Steps

1. **Clone Repository**: `git clone <repository_url>`
2. **Install Dependencies**: `pip install -r requirements.txt`
3. **Configure Spark**: Install Delta Lake packages and configure Spark session
4. **Setup Azure**: Configure Data Lake connection and authentication
5. **Environment Variables**: Set all required environment variables
6. **Validate Setup**: Run connection tests in setup notebooks

### Package Dependencies

```python
# Core packages
pyspark>=3.2.0
delta-spark>=2.0.0
pandas>=1.3.0
requests>=2.25.0

# Azure packages
azure-storage-blob>=12.0.0
azure-identity>=1.6.0

# Analysis packages
numpy>=1.21.0
matplotlib>=3.3.0
seaborn>=0.11.0
```

## Usage Guidelines

### Pipeline Execution Sequence

1. **Data Extraction Phase**:

   - Run `broward.api.etl.cases.pipeline.ipynb` for base case data
   - Execute `broward.api.etl.charges.pipeline.ipynb` for charge details
   - Process `broward.api.etl.events.pipelines.ipynb` for event data
   - Run `broward.api.etl.parties.pipeline.ipynb` for party information

2. **Data Processing Phase**:

   - Execute `broward.cases.analysis.pipelines.ipynb` for Delta Lake ingestion
   - Run data quality validation checks
   - Verify bronze layer table creation

3. **Analytics Phase**:
   - Run judge analysis notebooks for judicial insights
   - Execute attorney analysis for counsel performance
   - Process event analysis for pattern recognition

### Best Practices

**Data Extraction**:

- Monitor API rate limits and response times
- Implement retry logic for failed requests
- Validate data completeness after extraction
- Use incremental loading for large datasets

**Data Processing**:

- Optimize Spark cluster configuration for data volume
- Implement proper error handling and logging
- Use Delta Lake features for data versioning
- Monitor memory usage and optimize partitioning

**Analytics**:

- Cache frequently accessed datasets
- Use appropriate sampling for large-scale analysis
- Implement statistical significance testing
- Document analytical assumptions and limitations

### Performance Optimization

**Spark Configuration**:

```python
# Recommended Spark settings
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "true")
spark.conf.set("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
```

**Delta Lake Optimization**:

- Regular VACUUM operations for storage optimization
- Z-ORDER clustering for query performance
- Appropriate partitioning strategies by date/case type
- Delta table statistics maintenance

## Monitoring and Maintenance

### Data Quality Monitoring

- Automated data quality checks in pipelines
- Anomaly detection for unusual data patterns
- Completeness and accuracy metrics tracking
- Regular data profiling and validation

### Performance Monitoring

- Pipeline execution time tracking
- Resource utilization monitoring
- API response time and error rate tracking
- Delta Lake table optimization metrics

### Maintenance Tasks

- Regular Delta Lake table optimization (VACUUM, OPTIMIZE)
- Environment variable updates and rotation
- Dependency updates and security patches
- Documentation updates and code reviews

## Troubleshooting

### Common Issues

**API Connection Problems**:

- Verify API key validity and permissions
- Check network connectivity and firewall settings
- Monitor rate limit compliance
- Validate SSL/TLS certificate configuration

**Spark/Delta Lake Issues**:

- Verify Hadoop configuration and environment variables
- Check Delta Lake package compatibility
- Monitor memory allocation and garbage collection
- Validate Azure storage account permissions

**Data Quality Issues**:

- Review schema evolution and compatibility
- Check for data type mismatches
- Validate business rule compliance
- Monitor for unexpected null values or outliers

## Contributing

### Development Standards

- Follow PEP 8 Python coding standards
- Implement comprehensive error handling
- Add docstrings for all functions and classes
- Include unit tests for critical functionality
- Use semantic versioning for releases

### Code Review Process

- All changes require pull request approval
- Include data lineage impact assessment
- Validate data quality and performance impact
- Test with representative datasets
- Update documentation for any changes

### Testing Guidelines

- Unit tests for data transformation functions
- Integration tests for API connections
- End-to-end pipeline validation
- Performance regression testing
- Data quality validation tests

## Security and Compliance

### Data Security

- API keys and credentials stored securely
- Data encryption in transit and at rest
- Access control and authentication
- Audit logging for data access

### Privacy Compliance

- PII identification and handling
- Data retention policy compliance
- Access restriction for sensitive data
- Data anonymization for analytics

## Support and Documentation

### Getting Help

- Check inline documentation in notebooks
- Review error logs and troubleshooting guides
- Contact development team for technical support
- Refer to Azure and Spark documentation for platform issues

### Documentation Standards

- Keep README updated with pipeline changes
- Document data lineage and dependencies
- Maintain API documentation and examples
- Update environment setup instructions

## License and Legal

This project contains proprietary code and data processing pipelines for legal case management. Unauthorized distribution, modification, or use is strictly prohibited. All code and documentation are confidential and subject to applicable legal restrictions.

For questions about licensing or usage rights, contact the legal team or project administrators.
