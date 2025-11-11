import azure.functions as func
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from frontier_insurance.workflow_newbusiness import run_new_business_workflow
from agent_framework.azure import AzureOpenAIChatClient

app = func.FunctionApp()

@app.route(route="new-business", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def new_business(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function endpoint for processing new insurance applications.
    
    This endpoint triggers the complete new business workflow:
    1. Quote Generation
    2. Fraud Detection
    3. Underwriting
    4. Pricing
    5. Policy Issuance
    6. Billing
    
    Request Body:
        {
            "customer_name": "Alice Johnson",
            "coverage_type": "Auto",
            "coverage_amount": 100000,
            "deductible": 1000
        }
    
    Response:
        {
            "success": true,
            "policy_number": "POL-2025-001234",
            "decision": "APPROVE",
            "annual_premium": 1500,
            ...
        }
    """
    logging.info('New business request received')
    
    try:
        # Parse request body
        req_body = req.get_json()
        
        # Validate required fields
        required_fields = ['customer_name', 'coverage_type']
        for field in required_fields:
            if field not in req_body:
                return func.HttpResponse(
                    json.dumps({
                        'success': False,
                        'error': 'VALIDATION_ERROR',
                        'message': f'Missing required field: {field}'
                    }),
                    status_code=400,
                    mimetype='application/json'
                )
        
        # Extract parameters
        customer_name = req_body.get('customer_name')
        coverage_type = req_body.get('coverage_type', 'Auto')
        coverage_amount = req_body.get('coverage_amount', 100000)
        deductible = req_body.get('deductible', 1000)
        
        logging.info(f'Processing application for {customer_name}, {coverage_type}')
        
        # Track the request
        execution_id = f"exec-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Run the workflow
        result = run_new_business_workflow(
            customer_name=customer_name,
            coverage_type=coverage_type,
            coverage_amount=coverage_amount,
            deductible=deductible,
            execution_id=execution_id,
            trigger_source='Azure Functions API',
            trigger_type='API'
        )
        
        # Format response
        if result.get('success'):
            response_data = {
                'success': True,
                'policy_number': result.get('policy_number'),
                'decision': result.get('decision'),
                'risk_tier': result.get('risk_tier'),
                'annual_premium': result.get('annual_premium'),
                'monthly_premium': result.get('monthly_premium'),
                'effective_date': result.get('effective_date'),
                'message': f"Policy successfully issued for {customer_name}",
                'workflow_execution_id': execution_id,
                'details': {
                    'quote_id': result.get('quote_id'),
                    'fraud_score': result.get('fraud_score'),
                    'discounts_applied': result.get('discounts_applied', []),
                    'discount_percentage': result.get('discount_percentage', 0)
                }
            }
            status_code = 200
        else:
            response_data = {
                'success': False,
                'decision': result.get('decision', 'DECLINE'),
                'reason': result.get('reason', 'Application declined'),
                'message': result.get('message', 'Application could not be processed'),
                'workflow_execution_id': execution_id
            }
            status_code = 200  # Still 200, but success=false
        
        logging.info(f'Workflow completed: {result.get("decision")}')
        
        return func.HttpResponse(
            json.dumps(response_data, indent=2),
            status_code=status_code,
            mimetype='application/json'
        )
    
    except ValueError as e:
        logging.error(f'Validation error: {str(e)}')
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': str(e)
            }),
            status_code=400,
            mimetype='application/json'
        )
    
    except Exception as e:
        logging.error(f'Error processing new business: {str(e)}', exc_info=True)
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': 'An error occurred processing the application',
                'details': str(e) if os.getenv('ENVIRONMENT') == 'dev' else None
            }),
            status_code=500,
            mimetype='application/json'
        )


@app.route(route="health", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check endpoint for monitoring."""
    return func.HttpResponse(
        json.dumps({
            'status': 'healthy',
            'version': '2.0.0',
            'timestamp': datetime.utcnow().isoformat()
        }),
        mimetype='application/json'
    )
