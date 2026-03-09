# Important stuff for project


## Create a new app

These instructions will help you to create an app and import.

### Prerequisites
- Make sure whole app is set up.

#### Step 1: Create a new app
```bash
    python manage.py startapp yourappname
```

#### Step 2: Move the new app to apps/
```bash
    mv yourappname apps/
```

#### Step 3: Rename appname then import
- Go to yourappname > apps.py then change name = 'apps.yourappname'.
- Then go to root > settings.py, find **INSTALLED_APPS** and add 'apps.yourappname' as your last item.


## Naming convention

### Class name
- Class names should follow the UpperCaseCamelCase convention.

### Instance Variables
- Instance variable names should be all lower case.
- Words in an instance variable name should be separated by an underscore.
- Non-public instance variables should begin with a single underscore.
- If an instance name needs to be mangled, two underscores may begin its name.

### Methods
- Method names should be all lower case.
- Words in an method name should be separated by an underscore.
- Non-public method should begin with a single underscore.
- If a method name needs to be mangled, two underscores may begin its name.

### Method Arguments
- Instance methods should have their first argument named ‘self’.
- Class methods should have their first argument named ‘cls’,

### Functions
- Function names should be all lower case.
- Words in a function name should be separated by an underscore.

### Constants
- Constant names must be fully capitalized.
- Words in a constant name should be separated by an underscore.

### Testing
- Create dir for your app inside tests>yourapp>.... 
#### Testing file name
- test_yourfilename.py
#### Class testing file name
- YouClassName + Test (Ex: OpenAIAssistantsTests)
#### Test case name
- test_yourappname_action_etc (Ex: test_ai_create_threads_successfully, test_ai_create_new_message_raises_error_when_thread_id_is_empty)

