response = {
  "messages": [
    {
      "type": "HumanMessage",
      "content": "Send an email to john@example.com the subject is testing email and the body is test the body of the mail",
      "additional_kwargs": {},
      "response_metadata": {},
      "id": "09ee74a3-ae7f-4c81-a7a0-ba7cfca937e5"
    },
    {
      "type": "AIMessage",
      "content": "",
      "additional_kwargs": {
        "reasoning_content": "We need to send email. Use send_email function. Need fields: body, sender_id, subject.",
        "tool_calls": [
          {
            "id": "fc_cc18ac59-44eb-4fef-a073-a68a372083a2",
            "function": {
              "arguments": "{\"body\":\"test the body of the mail\",\"sender_id\":\"john@example.com\",\"subject\":\"testing email\"}",
              "name": "send_email"
            },
            "type": "function"
          }
        ]
      },
      "response_metadata": {
        "token_usage": {
          "completion_tokens": 193,
          "prompt_tokens": 176,
          "total_tokens": 369,
          "completion_time": 0.261898,
          "completion_tokens_details": {
            "reasoning_tokens": 143
          },
          "prompt_time": 0.004217,
          "queue_time": 0.315345,
          "total_time": 0.266116
        },
        "model_name": "openai/gpt-oss-120b",
        "system_fingerprint": "fp_ad87e22184",
        "service_tier": "on_demand",
        "finish_reason": "tool_calls",
        "logprobs": None,
        "model_provider": "groq"
      },
      "id": "lc_run--01a2a765-2f92-73a2-8fc1-c2516f7458dd-0",
      "tool_calls": [
        {
          "name": "send_email",
          "args": {
            "body": "test the body of the mail",
            "sender_id": "john@example.com",
            "subject": "testing email"
          },
          "id": "fc_cc18ac59-44eb-4fef-a073-a68a372083a2",
          "type": "tool_call"
        }
      ],
      "invalid_tool_calls": [],
      "usage_metadata": {
        "input_tokens": 176,
        "output_tokens": 193,
        "total_tokens": 369,
        "output_token_details": {
          "reasoning": 143
        }
      }
    },
    {
      "type": "ToolMessage",
      "content": "Email sent to john@example.com",
      "name": "send_email",
      "id": "lc_2fa7def5-88ee-412e-94ee-8013020abb34",
      "tool_call_id": "fc_cc18ac59-44eb-4fef-a073-a68a372083a2"
    },
    {
      "type": "AIMessage",
      "content": "Your email has been sent successfully. If you need anything else, just let me know!",
      "additional_kwargs": {
        "reasoning_content": "We need to send email to john@example.com. The function signature: send_email takes body, sender_id, subject. The response from function says Email sent to john@example.com. So it's done."
      },
      "response_metadata": {
        "token_usage": {
          "completion_tokens": 118,
          "prompt_tokens": 229,
          "total_tokens": 347,
          "completion_time": 0.177324,
          "completion_tokens_details": {
            "reasoning_tokens": 91
          },
          "prompt_time": 0.004992,
          "queue_time": 0.046628,
          "total_time": 0.182316
        },
        "model_name": "openai/gpt-oss-120b",
        "system_fingerprint": "fp_5ecd3bf5f0",
        "service_tier": "on_demand",
        "finish_reason": "stop",
        "logprobs": None,
        "model_provider": "groq"
      },
      "id": "lc_run--01a2a765-7bc3-7646-a36d-01a2fa4fdd1f-0",
      "tool_calls": [],
      "invalid_tool_calls": [],
      "usage_metadata": {
        "input_tokens": 229,
        "output_tokens": 118,
        "total_tokens": 347,
        "output_token_details": {
          "reasoning": 91
        }
      }
    }
  ]
}

response_list = response["messages"]
print(len(response_list))
for item in response_list:
    tool_calls = item.get("tool_calls", [])

    if tool_calls:
        print(tool_calls[0]["name"])
