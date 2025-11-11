import azure.functions as func
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from frontier_insurance.workflow_claims import run_claims_workflow

app = func.FunctionApp()

@app.route(route="claims", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def process_claim(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function endpoint for processing insurance claims.
    
    This endpoint triggers the complete claims workflow:
    1. Claims Intake
    2. Fraud Detection
    3. Claims Adjudication
    4. Payment Processing
    
    Request Body:
        {
            "policy_number": "POL-2025-001234",
            "claim_description": "Rear-end collision",
            "incident_date": "2024-11-10",
            "estimated_damage": 3500
        }
    
    Response:
        {
            "success": true,
            "claim_number": "CLM-2025-001234",
            "decision": "APPROVE",
            "settlement_amount": 2500,
            ...
        }
    """
    logging.info('Claims processing request received')
    
    try:
        # Parse request body
        req_body = req.get_json()
        
        # Validate required fields
        required_fields = ['policy_number', 'claim_description', 'incident_date']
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
        policy_number = req_body.get('policy_number')
        claim_description = req_body.get('claim_description')
        incident_date = req_body.get('incident_date')
        estimated_damage = req_body.get('estimated_damage', 0)
        
        logging.info(f'Processing claim for policy {policy_number}')
        
        # Track the request
        execution_id = f"exec-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Run the workflow
        result = run_claims_workflow(
            policy_number=policy_number,
            claim_description=claim_description,
            incident_date=incident_date,
            estimated_damage=estimated_damage,
            execution_id=execution_id,
            trigger_source='Azure Functions API',
            trigger_type='API'
        )
        
        # Format response
        if result.get('success'):
            response_data = {
                'success': True,
                'claim_number': result.get('claim_number'),
                'decision': result.get('decision'),
                'settlement_amount': result.get('settlement_amount'),
                'deductible_applied': result.get('deductible_applied'),
                'payment_timeline': result.get('payment_timeline', '3-5 business days'),
                'message': result.get('message', 'Claim processed successfully'),
                'workflow_execution_id': execution_id,
                'details': {
                    'fraud_score': result.get('fraud_score'),
                    'severity': result.get('severity'),
                    'routing': result.get('routing')
                }
            }
            status_code = 200
        else:
            response_data = {
                'success': False,
                'decision': result.get('decision', 'DENY'),
                'reason': result.get('reason', 'Claim denied'),
                'message': result.get('message', 'Claim could not be processed'),
                'workflow_execution_id': execution_id
            }
            status_code = 200
        
        logging.info(f'Claim workflow completed: {result.get("decision")}')
        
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
        logging.error(f'Error processing claim: {str(e)}', exc_info=True)
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': 'An error occurred processing the claim',
                'details': str(e) if os.getenv('ENVIRONMENT') == 'dev' else None
            }),
            status_code=500,
            mimetype='application/json'
        )


@app.route(route="claims/{claim_number}/status", methods=["GET"], auth_level=func.AuthLevel.FUNCTION)
def get_claim_status(req: func.HttpRequest) -> func.HttpResponse:
    """
    Get the status of a claim.
    
    Path Parameter:
        claim_number: Claim number (e.g., CLM-2025-001234)
    
    Response:
        {
            "success": true,
            "claim_number": "CLM-2025-001234",
            "status": "Settled",
            "decision": "APPROVE",
            ...
        }
    """
    logging.info('Claim status request received')
    
    try:
        claim_number = req.route_params.get('claim_number')
        
        if not claim_number:
            return func.HttpResponse(
                json.dumps({
                    'success': False,
                    'error': 'VALIDATION_ERROR',
                    'message': 'Claim number is required'
                }),
                status_code=400,
                mimetype='application/json'
            )
        
        # TODO: Lookup claim from database
        # For now, return mock response
        response_data = {
            'success': True,
            'claim_number': claim_number,
            'status': 'Settled',
            'decision': 'APPROVE',
            'settlement_amount': 2500,
            'payment_date': '2024-11-18',
            'payment_status': 'Processed',
            'message': 'Claim settled. Payment issued via ACH.'
        }
        
        return func.HttpResponse(
            json.dumps(response_data, indent=2),
            mimetype='application/json'
        )
    
    except Exception as e:
        logging.error(f'Error retrieving claim status: {str(e)}', exc_info=True)
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': 'An error occurred retrieving claim status'
            }),
            status_code=500,
            mimetype='application/json'
        )
