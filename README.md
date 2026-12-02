# ITU BDS MLOPS'26 - Project (V2) - Model Validator Action

## What is this?

GitHub Action for validating a trained image model (defective vs. clean vials).

It downloads your `model.pkl` from the workflow run, runs the model on a few fixture images that are bundled with the action, and compares each prediction with the expected label (`0` = clean, `1` = defective). The step fails if any prediction is wrong. The action sets up its own Python environment, so you do not need to install anything.

The fixture images in `fixtures/` and their expected labels:

<table>
  <tr>
    <td align="center"><img width="400" alt="Clean vial fixture image" src="fixtures/Clean_151_TLC00-20240326150919-041901.jpg"></td>
    <td align="center"><img width="400" alt="Defective vial fixture image" src="fixtures/Glass_039_TLC00-20240327111626-061101.jpg"></td>
  </tr>
  <tr>
    <td align="center"><code>0</code> = clean</td>
    <td align="center"><code>1</code> = defective</td>
  </tr>
</table>

Check the [project description](https://github.com/lasselundstenjensen/itu-sdse-project) for more information.


## How to use?

### 1. Export your model as `model.pkl`

Save the trained model as a single `model.pkl` file with [cloudpickle](https://github.com/cloudpipe/cloudpickle), with your own code included in the file. The action only has the file, not your repository, so a model that refers to your modules (for example `src.models.train`) will not load.

```python
import cloudpickle
import src  # your project's package

cloudpickle.register_pickle_by_value(src)  # put your code inside the file
with open("model.pkl", "wb") as f:
    cloudpickle.dump(model, f)
```

The action calls `model.predict(None, {"instances": images})`, where `images` is a list of base64-encoded JPEG images, and expects a dict with a `"predictions"` list of `0`/`1` labels, one per image. This is the same contract as the MLflow `PythonModel.predict(context, model_input)` method.

### 2. Upload the model to store it as an artifact in the workflow

```yaml
- name: Upload Model Artifact
  uses: actions/upload-artifact@v7.0.2
  with:
    name: model
    path: <your path>/model.pkl
```

The artifact should look like this when uploaded successfully (size may differ).

<img width="1000" alt="Uploaded model artifact in the workflow run" src="docs/model-artifact.png">

### 3. Run this inference test action

Insert the following code into your GitHub workflow after the model artifact has been uploaded in order to run a test inference on it. This will validate that the model was trained correctly.

```yaml
- name: Run Model Inference Test Action
  uses: lasselundstenjensen/itu-sdse-project-model-validator@main
  with:
    artifact_name: model
```

`artifact_name` is the `name` you used when uploading (default: `model`). The artifact must contain exactly one `.pkl` file.
